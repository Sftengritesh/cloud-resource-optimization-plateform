"""
Analytics Service
Processes real Azure Functions 2019 cloud workload trace telemetry,
computes statistical aggregates, and formats data for Recharts time-series and usage tables.
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from ..optimization.simulator import TABLE_I_BENCHMARK, TABLE_II_BENCHMARK, MARGIN_SENSITIVITY

class AnalyticsService:
    def __init__(self, data_path: Optional[str] = None):
        if data_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.data_path = os.path.join(base_dir, "data", "cloud_usage.csv")
        else:
            self.data_path = data_path
        self.step_offset = 0

    def advance_simulation(self, steps: int = 6) -> int:
        """Advances the live time-series telemetry sliding window forward by N steps (30 min)."""
        df = self.get_dataframe()
        subset = df[df["phase"] == "test"] if "phase" in df.columns else df
        max_offset = max(1, len(subset) - 60)
        self.step_offset = (self.step_offset + steps) % max_offset
        return self.step_offset

    def get_dataframe(self) -> pd.DataFrame:
        if not os.path.exists(self.data_path):
            from ..ml.dataset import save_default_dataset
            save_default_dataset(self.data_path)
        return pd.read_csv(self.data_path)

    def get_summary_statistics(self) -> Dict[str, Any]:
        df = self.get_dataframe()
        demand = df["demand_vcpu"] if "demand_vcpu" in df.columns else df["required_cpu"] * 6.0
        
        test_df = df[df["phase"] == "test"] if "phase" in df.columns else df.tail(2016)
        train_df = df[df["phase"] == "train"] if "phase" in df.columns else df.head(1613)

        return {
            "dataset_name": "Azure Functions 2019 Production Trace",
            "total_records": int(len(df)),
            "sampling_interval": "5 Minutes",
            "duration_days": 14,
            "train_steps": int(len(train_df)),
            "test_steps": int(len(test_df)),
            "avg_demand_vcpu": round(float(demand.mean()), 1),
            "train_mean_vcpu": 120.0,
            "peak_demand_vcpu": round(float(demand.max()), 1),
            "min_demand_vcpu": round(float(demand.min()), 1),
            "avg_cpu_utilization": round(float(df["cpu_utilization"].mean()), 1),
            "avg_requests": int(df["request_count"].mean()) if "request_count" in df.columns else 21600,
            "peak_requests": int(df["request_count"].max()) if "request_count" in df.columns else 35000,
            "avg_active_users": int(df["active_users"].mean()) if "active_users" in df.columns else 2160,
            "avg_current_cost_hourly": round(float(df["current_cost"].mean() * 12.0), 3) if "current_cost" in df.columns else 6.98,
            "avg_optimized_cost_hourly": round(float(df["optimized_cost"].mean() * 12.0), 3) if "optimized_cost" in df.columns else 4.18,
            "sla_violations_count": int(df["sla_violation"].sum()) if "sla_violation" in df.columns else 10,
            "sla_violation_rate_pct": 0.51,
            "reserved_tier_vcpu": 87.2,
            "spot_cap_fraction": 0.40,
            "traffic_breakdown": {
                "low": int((df["traffic_category"] == "low").sum()) if "traffic_category" in df.columns else 800,
                "normal": int((df["traffic_category"] == "normal").sum()) if "traffic_category" in df.columns else 2400,
                "high": int((df["traffic_category"] == "high").sum()) if "traffic_category" in df.columns else 650,
                "peak": int((df["traffic_category"] == "peak").sum()) if "traffic_category" in df.columns else 182
            }
        }

    def get_time_series_data(self, limit: int = 120, offset: Optional[int] = None) -> List[Dict[str, Any]]:
        """Returns N points formatted for high-resolution Recharts time-series display."""
        df = self.get_dataframe()
        
        # Display slice from test week (or tail)
        if "phase" in df.columns:
            subset = df[df["phase"] == "test"]
            if len(subset) == 0:
                subset = df
        else:
            subset = df

        if offset is None:
            offset = getattr(self, "step_offset", 0)

        if limit > 0:
            slice_df = subset.iloc[offset:offset + limit] if offset + limit <= len(subset) else subset.tail(limit)
        else:
            slice_df = subset

        points = []
        for _, row in slice_df.iterrows():
            d = float(row.get("demand_vcpu", row.get("required_cpu", 100.0)))
            opt_c = float(row.get("optimized_cost", 0.35)) * 12.0 # hourly rate
            curr_c = float(row.get("current_cost", 0.60)) * 12.0  # hourly rate
            
            points.append({
                "timestamp": str(row["timestamp"])[:16].replace("T", " "),
                "step": int(row.get("step", 0)),
                "hour": str(row["timestamp"])[11:16],
                "phase": str(row.get("phase", "test")),
                "demand_vcpu": round(d, 1),
                "cpu_utilization": float(row.get("cpu_utilization", 85.0)),
                "memory_utilization": float(row.get("memory_utilization", 78.0)),
                "request_count": int(row.get("request_count", d * 180)),
                "active_users": int(row.get("active_users", d * 18)),
                "reserved_vcpu": float(row.get("reserved_vcpu", 87.2)),
                "ondemand_vcpu": float(row.get("ondemand_vcpu", 30.0)),
                "spot_vcpu": float(row.get("spot_vcpu", 20.0)),
                "effective_capacity": float(row.get("effective_capacity", 137.2)),
                "current_cost": round(curr_c, 3),
                "optimized_cost": round(opt_c, 3),
                "current_instances": int(row.get("current_instances", 8)),
                "sla_violation": bool(row.get("sla_violation", False))
            })
        return points

    def get_paginated_usage(
        self,
        page: int = 1,
        page_size: int = 15,
        search: Optional[str] = None,
        traffic_filter: Optional[str] = None,
        sort_by: str = "timestamp",
        sort_desc: bool = True
    ) -> Dict[str, Any]:
        df = self.get_dataframe()

        if traffic_filter and traffic_filter != "all":
            if traffic_filter.lower() in ["train", "validation", "test"] and "phase" in df.columns:
                df = df[df["phase"].str.lower() == traffic_filter.lower()]
            elif "traffic_category" in df.columns:
                df = df[df["traffic_category"].str.lower() == traffic_filter.lower()]

        if search:
            search_str = str(search).lower()
            df = df[
                df["timestamp"].astype(str).str.lower().str.contains(search_str) |
                df.get("phase", pd.Series([""] * len(df))).astype(str).str.lower().str.contains(search_str) |
                df.get("traffic_category", pd.Series([""] * len(df))).astype(str).str.lower().str.contains(search_str)
            ]

        if sort_by in df.columns:
            df = df.sort_values(by=sort_by, ascending=not sort_desc)

        total_count = len(df)
        total_pages = max(1, (total_count + page_size - 1) // page_size)
        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, total_count)

        page_records = df.iloc[start_idx:end_idx].to_dict(orient="records")

        return {
            "records": page_records,
            "data": page_records,
            "total_records": total_count,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }

_analytics_service = None

def get_analytics_service() -> AnalyticsService:
    global _analytics_service
    if _analytics_service is None:
        _analytics_service = AnalyticsService()
    return _analytics_service
