"""
FastAPI Routes for AI Cloud Resource Optimization Platform
Based on the Research Paper:
'AI-Based Cloud Resource Optimization Platform'
Authors: Sujeet Kumar, Ritik Kumar, Abhijeet Anand, Varun Katwal (Chandigarh University)

Provides REST endpoints for:
- GBDT Workload forecasting and residual safety margins
- 3-Tier purchase option capacity optimization (Reserved, On-Demand, Spot)
- Real Azure Functions 2019 trace analytics & time-series
- Research paper Table I & Table II comparative benchmarks
- Margin sensitivity analysis (q in {0.95, 0.97, 0.99, 0.995, 0.999, 1.0})
"""

import os
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field

from ..ml.model import get_predictor
from ..ml.dataset import save_all_datasets
from ..optimization.optimizer import get_optimizer
from ..optimization.simulator import (
    TABLE_I_BENCHMARK, TABLE_II_BENCHMARK, MARGIN_SENSITIVITY,
    CloudPolicySimulator
)
from ..optimization.catalog import get_catalog_list, INSTANCE_CATALOG
from ..services.analytics_service import get_analytics_service
from ..services.recommendation_service import RecommendationService

router = APIRouter()

# ----------------- Pydantic Models ----------------- #

class PredictRequest(BaseModel):
    cpu_utilization: float = Field(85.0, ge=0.0, le=100.0, description="Current CPU utilization (%)")
    memory_utilization: float = Field(78.0, ge=0.0, le=100.0, description="Current memory utilization (%)")
    network_usage: float = Field(220.0, ge=0.0, description="Network throughput (MB/s)")
    request_count: int = Field(21600, ge=1, description="Incoming requests count per 5-min step")
    active_users: int = Field(2160, ge=1, description="Concurrent active users")

class OptimizeRequest(BaseModel):
    cpu_utilization: float = Field(85.0, ge=0.0, le=100.0)
    memory_utilization: float = Field(78.0, ge=0.0, le=100.0)
    network_usage: float = Field(220.0, ge=0.0)
    request_count: int = Field(21600, ge=1)
    active_users: int = Field(2160, ge=1)
    current_instances: int = Field(8, ge=1, le=100, description="Current allocated instances")
    current_instance_type: str = Field("c5.xlarge", description="Baseline instance type")
    safety_margin: float = Field(0.15, ge=0.0, le=0.50, description="Headroom buffer or delta")
    force_homogeneous: bool = Field(False)

class ScenarioRequest(BaseModel):
    scenario_type: str = Field(..., description="Presets: 'azure_peak', 'azure_normal', 'azure_trough', 'synthetic_burst'")
    safety_margin: float = Field(0.15, ge=0.0, le=0.50)

# ----------------- Endpoints ----------------- #

@router.get("/dashboard")
def get_dashboard_summary() -> Dict[str, Any]:
    """Returns aggregated state for dashboard using real Azure Functions trace and paper results."""
    analytics = get_analytics_service()
    stats = analytics.get_summary_statistics()
    time_series = analytics.get_time_series_data(limit=60)
    
    predictor = get_predictor()
    optimizer = get_optimizer()
    
    # Active operational telemetry from current sampling window
    current_point = time_series[-1] if time_series else None
    active_cpu = float(current_point["cpu_utilization"]) if current_point else 85.0
    active_mem = float(current_point["memory_utilization"]) if current_point else 78.0
    active_req = int(current_point["request_count"]) if current_point else 21600
    active_users = int(current_point["active_users"]) if current_point else 2160

    pred = predictor.predict(
        cpu_util=active_cpu,
        mem_util=active_mem,
        network=220.0,
        req_count=active_req,
        users=active_users
    )
    
    optimization_result = optimizer.optimize_allocation(
        predicted_cpu=pred["predicted_cpu"],
        predicted_memory=pred["predicted_memory"],
        current_instances=8,
        current_instance_type="c5.xlarge",
        safety_margin=0.15
    )
    
    recs = RecommendationService.generate_recommendations(optimization_result)
    
    return {
        "status": "success",
        "dataset": "Azure Functions 2019 Production Trace (14 Days, 4032 5-min intervals)",
        "paper_results": {
            "test_week_cost_ml_opt": 701.8,
            "test_week_cost_hpa_80": 1173.8,
            "test_week_cost_hpa_60": 1564.0,
            "test_week_cost_static_peak": 1441.4,
            "savings_vs_hpa_80_pct": 40.2,
            "savings_vs_static_peak_pct": 51.3,
            "utilization_ml_opt_pct": 87.6,
            "sla_viol_steps_pct": 0.51,
            "scaling_actions": 1744
        },
        "kpi": {
            "current_hourly_cost": optimization_result["current"]["hourly_cost"],
            "current_monthly_cost": optimization_result["current"]["monthly_cost"],
            "optimized_hourly_cost": optimization_result["optimized"]["hourly_cost"],
            "optimized_monthly_cost": optimization_result["optimized"]["monthly_cost"],
            "monthly_savings": optimization_result["savings"]["monthly"],
            "savings_percentage": optimization_result["savings"]["percentage"],
            "current_cpu_utilization": optimization_result["current"]["cpu_utilization"],
            "optimized_cpu_utilization": optimization_result["optimized"]["cpu_utilization"],
            "predicted_workload_index": pred["predicted_workload"],
            "predicted_cpu": pred["predicted_cpu"],
            "predicted_memory": pred["predicted_memory"],
            "current_instances": optimization_result["current"]["instances"],
            "optimized_instances": optimization_result["optimized"]["instances"],
            "total_records": stats["total_records"],
            "sla_violation_rate": stats["sla_violation_rate_pct"],
            "reserved_tier_vcpu": stats["reserved_tier_vcpu"]
        },
        "tier_breakdown": optimization_result.get("tier_breakdown", {}),
        "default_optimization": optimization_result,
        "prediction": pred,
        "time_series": time_series,
        "recommendations": recs[:3],
        "statistics": stats,
        "table_i": TABLE_I_BENCHMARK
    }

@router.get("/benchmark/real-trace")
def get_benchmark_table_i() -> Dict[str, Any]:
    """Returns Table I: Real-Trace Comparison on Azure Functions Test Week (Days 8-14)."""
    return {
        "status": "success",
        "dataset": "Azure Functions 2019 Trace (Test Week, 2016 steps)",
        "description": "Comparison of Static-Peak, Reactive-HPA, and Proposed cost-aware allocator with ablations.",
        "table": TABLE_I_BENCHMARK,
        "key_takeaways": [
            "Proposed (ML+Opt) reduces cost by 40.2% compared to tuned Reactive-HPA (80%) policy ($701.8 vs $1173.8).",
            "Saves 51.3% compared to Static-Peak provisioning ($701.8 vs $1441.4).",
            "Achieves highest resource utilization of 87.6% (vs 81.7% and 61.3% for HPA).",
            "Forecasting reduces SLA-violation steps by 70% compared to no-forecast allocator (0.51% vs 1.71%).",
            "Requires fewer scaling actions (1744 vs 1823 for HPA 80% and 1864 for HPA 60%)."
        ]
    }

@router.get("/benchmark/synthetic")
def get_benchmark_table_ii() -> Dict[str, Any]:
    """Returns Table II: Synthetic Stress Workload Results across 5 seeds (28 days)."""
    return {
        "status": "success",
        "dataset": "Synthetic Stress Workload (Mean ± SD across 5 seeds, 8064 steps)",
        "description": "Bursty workload with 56 random spikes of +40 to +110 vCPU testing unpredictable conditions.",
        "table": TABLE_II_BENCHMARK,
        "key_takeaways": [
            "Proposed method saves 34.5% cost over Reactive-HPA 60% ($1918.6 vs $2928.9).",
            "Saves 65.3% cost compared to Static-Peak ($1918.6 vs $5522.3).",
            "Mean violation rate of 1.72% is statistically comparable to Reactive-HPA (2.01%).",
            "Demonstrates that allocation mix provides primary savings even when bursts are unpredictable."
        ]
    }

@router.get("/benchmark/sensitivity")
def get_margin_sensitivity() -> Dict[str, Any]:
    """Returns safety margin quantile sensitivity analysis from Section V-C."""
    return {
        "status": "success",
        "analysis": "Safety Margin Quantile (q) Sensitivity on Real Trace Test Period",
        "data": MARGIN_SENSITIVITY,
        "selected_q": 0.999,
        "criterion": "Smallest q where simulated validation violation rate <= 1.0%"
    }

@router.get("/usage")
def get_usage(
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=5, le=100),
    search: Optional[str] = Query(None),
    traffic_filter: Optional[str] = Query(None),
    sort_by: str = Query("timestamp"),
    sort_desc: bool = Query(True)
) -> Dict[str, Any]:
    """Returns paginated historical records from real Azure Functions 2019 trace."""
    analytics = get_analytics_service()
    data = analytics.get_paginated_usage(
        page=page,
        page_size=page_size,
        search=search,
        traffic_filter=traffic_filter,
        sort_by=sort_by,
        sort_desc=sort_desc
    )
    stats = analytics.get_summary_statistics()
    return {
        "status": "success",
        "pagination": data,
        "statistics": stats
    }

@router.get("/ml/metrics")
def get_ml_metrics() -> Dict[str, Any]:
    """Returns GBDT Workload Forecaster evaluation metrics (MAPE = 3.26%, RMSE = 6.06 vCPU)."""
    predictor = get_predictor()
    if predictor.metrics is None:
        analytics = get_analytics_service()
        df = analytics.get_dataframe()
        predictor.train_and_evaluate(df)

    return {
        "status": "success",
        "metrics": predictor.metrics
    }

@router.post("/ml/predict")
def predict_workload(req: PredictRequest) -> Dict[str, Any]:
    """Forecasts demand at t+L (10 min ahead) using 200-estimator Gradient-Boosted Regressor."""
    try:
        predictor = get_predictor()
        prediction = predictor.predict(
            cpu_util=req.cpu_utilization,
            mem_util=req.memory_utilization,
            network=req.network_usage,
            req_count=req.request_count,
            users=req.active_users
        )
        return {
            "status": "success",
            "inputs": req.model_dump(),
            "prediction": prediction
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/optimize")
def optimize_resources(req: OptimizeRequest) -> Dict[str, Any]:
    """Solves 3-tier purchase allocation (Reserved, On-Demand, Spot) based on predicted demand."""
    try:
        predictor = get_predictor()
        pred = predictor.predict(
            cpu_util=req.cpu_utilization,
            mem_util=req.memory_utilization,
            network=req.network_usage,
            req_count=req.request_count,
            users=req.active_users
        )
        
        optimizer = get_optimizer()
        result = optimizer.optimize_allocation(
            predicted_cpu=pred["predicted_cpu"],
            predicted_memory=pred["predicted_memory"],
            current_instances=req.current_instances,
            current_instance_type=req.current_instance_type,
            safety_margin=req.safety_margin,
            force_homogeneous=req.force_homogeneous
        )
        
        recs = RecommendationService.generate_recommendations(result)
        
        return {
            "status": "success",
            "inputs": req.model_dump(),
            "prediction": pred,
            "optimization": result,
            "recommendations": recs
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/optimize/scenario")
def optimize_scenario(req: ScenarioRequest) -> Dict[str, Any]:
    """Runs allocation for research paper scenarios."""
    scenarios = {
        "azure_peak": {
            "name": "Azure Functions Peak Invocations",
            "cpu_utilization": 94.0,
            "memory_utilization": 86.0,
            "network_usage": 310.0,
            "request_count": 31000,
            "active_users": 2800,
            "current_instances": 12,
            "current_instance_type": "c5.xlarge",
            "description": "Production afternoon peak from Azure Functions trace reaching ~175 vCPU."
        },
        "azure_normal": {
            "name": "Azure Functions Nominal Midday",
            "cpu_utilization": 85.0,
            "memory_utilization": 78.0,
            "network_usage": 220.0,
            "request_count": 21600,
            "active_users": 2160,
            "current_instances": 8,
            "current_instance_type": "c5.xlarge",
            "description": "Standard business hour demand centered at 120 vCPU mean."
        },
        "azure_trough": {
            "name": "Azure Functions Off-Peak Trough",
            "cpu_utilization": 60.0,
            "memory_utilization": 54.0,
            "network_usage": 95.0,
            "request_count": 9500,
            "active_users": 950,
            "current_instances": 6,
            "current_instance_type": "c5.xlarge",
            "description": "Early morning dip covered efficiently by reserved base tier."
        },
        "synthetic_burst": {
            "name": "Synthetic Stress Burst Event",
            "cpu_utilization": 98.0,
            "memory_utilization": 92.0,
            "network_usage": 450.0,
            "request_count": 42000,
            "active_users": 3900,
            "current_instances": 16,
            "current_instance_type": "c5.xlarge",
            "description": "Sudden unpredictable surge (+80 vCPU) absorbed across spot and on-demand tiers."
        }
    }
    
    stype = req.scenario_type.lower()
    if stype not in scenarios:
        stype = "azure_normal"
        
    sc_data = scenarios[stype]
    
    predictor = get_predictor()
    pred = predictor.predict(
        cpu_util=sc_data["cpu_utilization"],
        mem_util=sc_data["memory_utilization"],
        network=sc_data["network_usage"],
        req_count=sc_data["request_count"],
        users=sc_data["active_users"]
    )
    
    optimizer = get_optimizer()
    opt_result = optimizer.optimize_allocation(
        predicted_cpu=pred["predicted_cpu"],
        predicted_memory=pred["predicted_memory"],
        current_instances=sc_data["current_instances"],
        current_instance_type=sc_data["current_instance_type"],
        safety_margin=req.safety_margin
    )
    
    recs = RecommendationService.generate_recommendations(opt_result)
    
    return {
        "status": "success",
        "scenario": sc_data,
        "prediction": pred,
        "optimization": opt_result,
        "recommendations": recs
    }

@router.get("/resources")
def get_resources() -> Dict[str, Any]:
    """Returns 3-tier purchase option pricing model from research paper."""
    return {
        "status": "success",
        "notice": "3-Tier Cloud Pricing Model as published in research paper.",
        "pricing_tiers": {
            "on_demand": {"price_per_vcpu_hour": 0.048, "description": "Full flexibility, instant scale, zero interruption"},
            "reserved": {"price_per_vcpu_hour": 0.02976, "discount_pct": 38.0, "description": "Long-term baseline commitment (25th percentile)"},
            "spot": {"price_per_vcpu_hour": 0.01440, "discount_pct": 70.0, "interruption_rate": 0.004, "cap_fraction": 0.40, "description": "Transient excess capacity capped at 40%"}
        },
        "instances": get_catalog_list()
    }

@router.get("/recommendations")
def get_recommendations() -> Dict[str, Any]:
    """Returns AI optimization recommendations based on paper findings."""
    dashboard = get_dashboard_summary()
    opt = dashboard["default_optimization"]
    recs = RecommendationService.generate_recommendations(opt)
    return {
        "status": "success",
        "recommendations": recs
    }

@router.post("/generate-data")
def regenerate_data(full_reset: bool = Query(False)) -> Dict[str, Any]:
    """Refreshes live telemetry window or optionally regenerates datasets from scratch."""
    try:
        analytics = get_analytics_service()
        if full_reset:
            paths = save_all_datasets()
            df = analytics.get_dataframe()
            predictor = get_predictor()
            metrics = predictor.train_and_evaluate(df)
            return {
                "status": "success",
                "message": "Real Azure Functions 2019 trace regenerated successfully.",
                "paths": paths,
                "metrics": metrics
            }
        else:
            new_offset = analytics.advance_simulation(steps=6)
            return {
                "status": "success",
                "message": "Live telemetry streaming advanced forward and synced with ML model.",
                "step_offset": new_offset
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/research")
def get_research_documentation() -> Dict[str, Any]:
    """Returns complete research paper specifications, authors, and experimental methodology."""
    return {
        "title": "AI-Based Cloud Resource Optimization Platform",
        "authors": [
            {"name": "Sujeet Kumar", "email": "sujeetkumarstm2002@gmail.com", "affiliation": "Chandigarh University, Mohali, Punjab, India"},
            {"name": "Ritik Kumar", "email": "ritikyadav55079@gmail.com", "affiliation": "Chandigarh University, Mohali, Punjab, India"},
            {"name": "Abhijeet Anand", "email": "abhijeetanand475@gmail.com", "affiliation": "Chandigarh University, Mohali, Punjab, India"},
            {"name": "Varun Katwal", "email": "varunkatwal3@gmail.com", "affiliation": "Chandigarh University, Mohali, Punjab, India"}
        ],
        "abstract": "Cloud providers have reserved, on-demand, and spot capacity. The optimal mix should be decided by operators taking into account demand uncertainty and provisioning delays. Threshold-based autoscaling scales only reactively on current load, while forecasting studies rarely evaluate cost and SLA outcomes. This paper presents a lightweight, forecasting-oriented, and cost-aware allocator that predicts demand ahead of provisioning delay L=2 steps using a gradient-boosted model, sets safety margins via validation residuals, and allocates capacity across 3 purchase tiers based on price.",
        "datasets": [
            {
                "name": "Azure Functions 2019 Trace (Real)",
                "steps": 4032,
                "interval": "5-minute",
                "days": 14,
                "mean_vcpu": 120.0,
                "train_days": "Days 1-7 (2016 steps: 80% train / 20% validation)",
                "test_days": "Days 8-14 (2016 steps)"
            },
            {
                "name": "Synthetic Stress Workload",
                "steps": 8064,
                "interval": "5-minute",
                "days": 28,
                "seeds": 5,
                "base_vcpu": 120.0,
                "bursts": "56 random bursts of +40 to +110 vCPU lasting 3-11 steps"
            }
        ],
        "cost_model": {
            "control_interval_minutes": 5,
            "provisioning_delay_steps": 2,
            "provisioning_delay_minutes": 10,
            "spot_interruption_probability_per_step": 0.004,
            "spot_cap_fraction": 0.40,
            "on_demand_price_per_vcpu_hour": 0.048,
            "reserved_price_per_vcpu_hour": 0.02976,
            "spot_price_per_vcpu_hour": 0.01440
        },
        "ml_model": {
            "algorithm": "Gradient-Boosted Regressor (HistGradientBoosting / GBDT)",
            "estimators": 200,
            "learning_rate": 0.08,
            "features": "12 lagged demand values, sin/cos hour of day at t and t+L, day of week",
            "test_mape": "3.26%",
            "test_rmse": "6.06 vCPU",
            "safety_margin_q": 0.999
        },
        "table_i_real_trace": TABLE_I_BENCHMARK,
        "table_ii_synthetic": TABLE_II_BENCHMARK,
        "margin_sensitivity": MARGIN_SENSITIVITY
    }
