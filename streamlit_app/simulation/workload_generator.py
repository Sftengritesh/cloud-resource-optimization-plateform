"""
Workload data generators: Azure-trace-like and fully synthetic vCPU demand.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

STEPS_PER_DAY = 288  # one 5-min step per row


# ── Azure-trace generator ─────────────────────────────────────────────────────

def generate_azure_trace(random_state: int = 42) -> pd.DataFrame:
    """
    Simulate 14 days of 5-minute vCPU demand resembling an Azure VM trace.

    Layout
    ------
    * Days 1-7  → train (first 80 %) + val (last 20 %) chronological split
    * Days 8-14 → test

    Parameters
    ----------
    random_state : RNG seed for reproducibility.

    Returns
    -------
    pd.DataFrame with columns:
        timestamp, step, demand_vcpu, phase, day_of_week, hour
    """
    rng = np.random.default_rng(random_state)

    n_days = 14
    n_steps = n_days * STEPS_PER_DAY  # 4032

    base = 120.0
    diurnal_amp = 25.0
    ar_sigma = 1.25
    weekend_offset = -13.0

    demand = np.zeros(n_steps, dtype=float)
    # AR(1) noise component
    ar_noise = np.zeros(n_steps, dtype=float)
    ar_noise[0] = rng.normal(0, ar_sigma)
    phi = 0.85  # AR coefficient
    for t in range(1, n_steps):
        ar_noise[t] = phi * ar_noise[t - 1] + rng.normal(0, ar_sigma)

    for t in range(n_steps):
        day = t // STEPS_PER_DAY          # 0-indexed
        step_in_day = t % STEPS_PER_DAY
        hour = step_in_day * (24 / STEPS_PER_DAY)   # fractional hour

        # Diurnal pattern: peak ~13:00, trough ~04:00
        diurnal = diurnal_amp * np.sin(2 * np.pi * (hour - 4) / 24)

        # Weekend suppression (day % 7 in {5, 6} = Sat, Sun)
        dow = day % 7
        weekend = weekend_offset if dow >= 5 else 0.0

        demand[t] = base + diurnal + weekend + ar_noise[t]

    demand = np.maximum(demand, 0.0)

    # Calibrate so that the training portion mean == 120.0
    train_days = 7
    train_steps = train_days * STEPS_PER_DAY  # 2016
    train_demand = demand[:train_steps]
    shift = 120.0 - train_demand.mean()
    demand += shift
    demand = np.maximum(demand, 0.0)

    # Phase assignment
    # Train+val = first 7 days (steps 0…2015); 80/20 split
    val_start = int(train_steps * 0.8)  # step 1612
    phases = []
    for t in range(n_steps):
        if t < val_start:
            phases.append("train")
        elif t < train_steps:
            phases.append("val")
        else:
            phases.append("test")

    timestamps = pd.date_range("2024-01-01", periods=n_steps, freq="5min")

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "step": np.arange(n_steps),
            "demand_vcpu": demand,
            "phase": phases,
            "day_of_week": [(t // STEPS_PER_DAY) % 7 for t in range(n_steps)],
            "hour": [(t % STEPS_PER_DAY) * (24 / STEPS_PER_DAY) for t in range(n_steps)],
        }
    )
    return df


# ── Synthetic generator ───────────────────────────────────────────────────────

def generate_synthetic(seed: int = 42) -> pd.DataFrame:
    """
    Generate 28 days of fully synthetic vCPU demand with burst events.

    Layout
    ------
    * Days 1-14  → train
    * Days 15-28 → test

    Parameters
    ----------
    seed : RNG seed.

    Returns
    -------
    pd.DataFrame with the same columns as generate_azure_trace().
    """
    rng = np.random.default_rng(seed)

    n_days = 28
    n_steps = n_days * STEPS_PER_DAY  # 8064

    base = 120.0
    diurnal_amp = 30.0
    noise_sigma = 8.0
    weekend_offset = -35.0

    demand = np.zeros(n_steps, dtype=float)

    for t in range(n_steps):
        day = t // STEPS_PER_DAY
        step_in_day = t % STEPS_PER_DAY
        hour = step_in_day * (24 / STEPS_PER_DAY)

        diurnal = diurnal_amp * np.sin(2 * np.pi * (hour - 4) / 24)
        dow = day % 7
        weekend = weekend_offset if dow >= 5 else 0.0
        noise = rng.normal(0, noise_sigma)

        demand[t] = base + diurnal + weekend + noise

    # 56 random bursts, each lasting 3–11 steps, amplitude 40–110 vCPU
    n_bursts = 56
    for _ in range(n_bursts):
        burst_start = rng.integers(0, n_steps - 11)
        burst_len = int(rng.integers(3, 12))
        burst_amp = float(rng.uniform(40, 110))
        end = min(burst_start + burst_len, n_steps)
        demand[burst_start:end] += burst_amp

    demand = np.maximum(demand, 0.0)

    # Phase assignment
    train_steps = 14 * STEPS_PER_DAY  # 4032
    phases = ["train" if t < train_steps else "test" for t in range(n_steps)]

    timestamps = pd.date_range("2024-01-01", periods=n_steps, freq="5min")

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "step": np.arange(n_steps),
            "demand_vcpu": demand,
            "phase": phases,
            "day_of_week": [(t // STEPS_PER_DAY) % 7 for t in range(n_steps)],
            "hour": [(t % STEPS_PER_DAY) * (24 / STEPS_PER_DAY) for t in range(n_steps)],
        }
    )
    return df
