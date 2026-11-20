"""
Unit tests for AI-Based Cloud Resource Optimization Platform.
Runs with pytest:
    pytest streamlit_app/tests/
"""

import math
import os
import sys
import numpy as np
import pandas as pd
import pytest

# Ensure app root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.forecasting import WorkloadForecaster
from simulation.resource_allocator import CloudResourceAllocator, PRICE_OD, PRICE_RES, PRICE_SPOT, STEP_HOURS
from simulation.workload_generator import generate_azure_trace, generate_synthetic
from utils.data_loader import detect_demand_column, normalize_demand
from utils.metrics import compute_forecast_metrics, compute_simulation_metrics
from utils.report_generator import generate_pdf_report


def test_azure_workload_generator():
    """Verify Azure trace generation shape, columns, and mean calibration."""
    df = generate_azure_trace(random_state=42)
    assert len(df) == 4032, "Azure trace must have exactly 4032 5-minute steps (14 days)"
    assert "demand_vcpu" in df.columns
    assert "phase" in df.columns
    assert (df["demand_vcpu"] >= 0).all(), "vCPU demand cannot be negative"
    train_df = df[df["phase"] == "train"]
    # Train mean should be near 120 vCPU
    assert 115.0 <= train_df["demand_vcpu"].mean() <= 125.0


def test_synthetic_workload_generator():
    """Verify 28-day synthetic stress workload generator."""
    df = generate_synthetic(seed=42)
    assert len(df) == 8064, "Synthetic workload must have 8064 steps (28 days)"
    assert "demand_vcpu" in df.columns
    assert (df["demand_vcpu"] >= 0).all()


def test_workload_forecaster_no_leakage():
    """Verify feature extractor does not leak future data."""
    series = np.arange(100, dtype=float)
    forecaster = WorkloadForecaster()
    L = 2
    X, y = forecaster.extract_features(series, L=L)
    # Target y[0] should be series[12 + L] = series[14] = 14.0
    assert y[0] == 14.0
    # Lag features for sample 0 are series[0:12], none >= 12
    assert (X[0, :12] <= 11.0).all()
    assert X.shape[1] == 17, "Must have exactly 17 features (12 lags + 5 temporal)"


def test_resource_allocation_formulas():
    """Verify three-tier formulas match research paper specification."""
    allocator = CloudResourceAllocator()
    series = np.array([100.0, 150.0, 120.0, 80.0])
    reserved_r = 90.0
    safety_delta = 10.0

    df = allocator.allocate_proposed(
        demand_series=series,
        reserved_r=reserved_r,
        safety_delta=safety_delta,
        L=2,
        use_forecast=False,  # uses actual demand + delta
        use_spot=True,
        seed=42,
    )

    # For step 0: demand = 100
    # D(0) = ceil(100 + 10) = 110
    # R = ceil(90) = 90
    # E(0) = 110 - 90 = 20
    # S(0) = min(floor(0.4 * 20), floor(0.4 * 110)) = min(8, 44) = 8
    # O(0) = 20 - 8 = 12
    # Eff_cap = R + O + S - I = 90 + 12 + 8 - 0 = 110
    row0 = df.iloc[0]
    assert row0["target_cap"] == 110
    assert row0["reserved"] == 90
    assert row0["spot"] == 8
    assert row0["ondemand"] == 12
    assert row0["effective_cap"] >= 109  # allowing up to 1 interruption
    assert not row0["sla_violation"]  # 100 <= 110


def test_cost_calculation():
    """Verify 5-minute step hourly cost calculation."""
    allocator = CloudResourceAllocator()
    series = np.array([100.0])
    df = allocator.allocate_proposed(
        demand_series=series,
        reserved_r=50.0,
        safety_delta=0.0,
        use_forecast=False,
        use_spot=False,  # R=50, O=50, S=0
    )
    row = df.iloc[0]
    expected_hourly = 50.0 * PRICE_RES + 50.0 * PRICE_OD
    expected_step_cost = expected_hourly * (5.0 / 60.0)
    assert math.isclose(row["cost_step"], expected_step_cost, rel_tol=1e-4)


def test_all_six_policies():
    """Verify run_all_policies returns all 6 baseline comparisons."""
    allocator = CloudResourceAllocator()
    demand = np.array([120.0, 130.0, 110.0, 140.0, 115.0] * 20)
    res = allocator.run_all_policies(
        demand_series=demand,
        reserved_r=100.0,
        safety_delta=15.0,
        train_peak=140.0,
        seed=42
    )

    expected_policies = [
        "Static-Peak",
        "HPA-60%",
        "HPA-80%",
        "No-Forecast",
        "No-Spot",
        "ML+Opt (Proposed)"
    ]
    for p in expected_policies:
        assert p in res, f"Policy {p} must be present in simulation results"
        assert "df" in res[p]
        assert "metrics" in res[p]
        assert res[p]["metrics"]["total_cost"] > 0


def test_pdf_report_generation():
    """Verify PDF generator produces valid PDF bytes."""
    ds_info = {
        "name": "Azure Functions 2019 Production Trace",
        "n_steps": 200,
        "eval_steps": 100,
        "train_end": 100,
        "reserved_r": 85.0,
        "safety_delta": 18.0,
        "train_peak": 150.0
    }
    fm = {"mae": 4.5, "rmse": 6.2, "mape": 5.1, "r2": 0.88}
    sim_res = {
        "Static-Peak": {"metrics": {"total_cost": 1400.0, "sla_viol_pct": 0.2, "scaling_actions": 0, "spot_interruptions": 0}},
        "HPA-80%": {"metrics": {"total_cost": 1150.0, "sla_viol_pct": 0.1, "scaling_actions": 50, "spot_interruptions": 0}},
        "ML+Opt (Proposed)": {"metrics": {"total_cost": 710.0, "sla_viol_pct": 0.5, "scaling_actions": 45, "spot_interruptions": 2}},
    }
    pdf_bytes = generate_pdf_report(ds_info, fm, sim_res)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF-"), "Generated report must be a valid PDF document"
