"""
Metric computation utilities for forecasting and simulation results.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ── Forecast metrics ──────────────────────────────────────────────────────────

def compute_forecast_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> dict:
    """
    Compute standard regression metrics for a forecasting model.

    Parameters
    ----------
    y_true : Ground-truth demand values.
    y_pred : Model predictions.

    Returns
    -------
    dict with keys: mae, rmse, mape, r2
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))

    nonzero = y_true != 0
    if nonzero.any():
        mape = float(
            np.mean(np.abs((y_true[nonzero] - y_pred[nonzero]) / y_true[nonzero])) * 100
        )
    else:
        mape = float("nan")

    return {"mae": mae, "rmse": rmse, "mape": mape, "r2": r2}


# ── Simulation metrics ────────────────────────────────────────────────────────

def compute_simulation_metrics(sim_df: pd.DataFrame) -> dict:
    """
    Summarise a simulation result DataFrame produced by CloudResourceAllocator.

    Parameters
    ----------
    sim_df : DataFrame with columns including:
             demand, effective_cap, sla_violation, cost_step,
             spot, interrupted, scaling_action.

    Returns
    -------
    dict with keys:
        total_cost          – total $ cost across all steps.
        sla_viol_pct        – % of steps with an SLA violation.
        avg_utilization     – mean (demand / effective_cap), capped at 1.
        scaling_actions     – total number of scaling events.
        spot_interruptions  – total Spot interruptions.
        unmet_demand_vcpu   – total vCPU-steps of unmet demand.
    """
    total_cost = float(sim_df["cost_step"].sum())

    n = len(sim_df)
    sla_viol_pct = float(sim_df["sla_violation"].sum() / n * 100) if n > 0 else 0.0

    # Utilization: demand / effective_cap, clipped to [0, 1] expressed as percentage
    eff_cap = sim_df["effective_cap"].replace(0, np.nan)
    util = (sim_df["demand"] / eff_cap).clip(upper=1.0)
    avg_utilization = float(util.mean() * 100.0)

    scaling_actions = int(sim_df["scaling_action"].sum())

    spot_interruptions = int(sim_df["interrupted"].sum()) if "interrupted" in sim_df.columns else 0

    # Unmet demand = sum of (demand - effective_cap) where demand > effective_cap
    unmet = (sim_df["demand"] - sim_df["effective_cap"]).clip(lower=0)
    unmet_demand_vcpu = float(unmet.sum())

    return {
        "total_cost": total_cost,
        "sla_viol_pct": sla_viol_pct,
        "avg_utilization": avg_utilization,
        "scaling_actions": scaling_actions,
        "spot_interruptions": spot_interruptions,
        "unmet_demand_vcpu": unmet_demand_vcpu,
    }
