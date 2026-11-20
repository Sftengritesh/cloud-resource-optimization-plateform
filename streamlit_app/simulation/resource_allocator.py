"""
CloudResourceAllocator: multi-policy cloud resource allocation simulator.

Policies
--------
* Proposed   – ML-forecast-aware, mixed Reserved + Spot + On-Demand
* Static Peak – over-provision to 110 % of training peak, all On-Demand
* HPA         – reactive horizontal pod autoscaler proxy, all On-Demand
"""

from __future__ import annotations

import math
from typing import Optional

import numpy as np
import pandas as pd

# ── Pricing constants ($/vCPU-hour) ──────────────────────────────────────────
PRICE_OD: float = 0.048
PRICE_RES: float = 0.02976
PRICE_SPOT: float = 0.0144

# ── Operational constants ─────────────────────────────────────────────────────
STEP_HOURS: float = 5 / 60      # each step is 5 minutes
SPOT_RHO: float = 0.004         # per-unit Spot interruption probability
SPOT_CAP: float = 0.40          # max fraction of excess covered by Spot


# ── Schema helper ─────────────────────────────────────────────────────────────

def _empty_df() -> pd.DataFrame:
    return pd.DataFrame(
        columns=[
            "step", "demand", "forecast", "target_cap",
            "reserved", "spot", "ondemand", "interrupted",
            "effective_cap", "sla_violation",
            "cost_step", "cost_reserved", "cost_spot", "cost_ondemand",
            "scaling_action",
        ]
    )


class CloudResourceAllocator:
    """
    Simulates cloud resource allocation under three policies.
    """

    def __init__(self, forecaster=None) -> None:
        """
        Parameters
        ----------
        forecaster : WorkloadForecaster instance (optional; can be passed to
                     run_all_policies).
        """
        self.forecaster = forecaster

    # ── Proposed policy ───────────────────────────────────────────────────────

    def allocate_proposed(
        self,
        demand_series,
        reserved_r: float,
        safety_delta: float,
        L: int = 2,
        use_forecast: bool = True,
        use_spot: bool = True,
        seed: int = 42,
        forecaster=None,
    ) -> pd.DataFrame:
        """
        ML-aware allocation with Reserved + Spot + On-Demand mix.

        Parameters
        ----------
        demand_series : array-like of vCPU demand values.
        reserved_r    : constant reserved capacity (vCPUs).
        safety_delta  : safety margin added to forecast.
        L             : forecast look-ahead horizon.
        use_forecast  : if False, use actual demand + safety_delta.
        use_spot      : if False, skip Spot instances.
        seed          : RNG seed for Spot interruptions.
        forecaster    : WorkloadForecaster; falls back to self.forecaster.

        Returns
        -------
        pd.DataFrame with one row per step.
        """
        fc = forecaster or self.forecaster
        series = np.asarray(demand_series, dtype=float)
        n = len(series)
        rng = np.random.default_rng(seed)

        R = math.ceil(reserved_r)

        rows = []
        prev_D = None

        for t in range(n):
            # ── Forecast ──────────────────────────────────────────────────────
            if use_forecast and fc is not None and fc.is_fitted and t >= 12:
                raw_fc = fc.predict_next(series[: t + 1], L=L)
            else:
                raw_fc = float(series[t])  # fall back to current demand

            # ── Target capacity D(t) ─────────────────────────────────────────
            D = math.ceil(raw_fc + safety_delta)
            D = max(D, 0)

            # ── Excess over reserved ─────────────────────────────────────────
            E = max(D - R, 0)

            # ── Spot allocation ───────────────────────────────────────────────
            if use_spot:
                S = min(math.floor(SPOT_CAP * E), math.floor(SPOT_CAP * D))
            else:
                S = 0

            # ── On-demand ─────────────────────────────────────────────────────
            O = max(E - S, 0)

            # ── Spot interruptions ────────────────────────────────────────────
            I = int(rng.binomial(int(S), SPOT_RHO)) if S > 0 else 0

            # ── Effective capacity ────────────────────────────────────────────
            eff_cap = R + O + S - I

            # ── SLA violation ─────────────────────────────────────────────────
            sla_viol = bool(series[t] > eff_cap)

            # ── Costs ─────────────────────────────────────────────────────────
            cost_res = R * PRICE_RES * STEP_HOURS
            cost_spot = S * PRICE_SPOT * STEP_HOURS
            cost_od = O * PRICE_OD * STEP_HOURS
            cost_step = cost_res + cost_spot + cost_od

            # ── Scaling action ────────────────────────────────────────────────
            scaling_action = 0 if (prev_D is not None and D == prev_D) else 1
            prev_D = D

            rows.append(
                {
                    "step": t,
                    "demand": float(series[t]),
                    "forecast": raw_fc,
                    "target_cap": D,
                    "reserved": R,
                    "spot": S,
                    "ondemand": O,
                    "interrupted": I,
                    "effective_cap": eff_cap,
                    "sla_violation": sla_viol,
                    "cost_step": cost_step,
                    "cost_reserved": cost_res,
                    "cost_spot": cost_spot,
                    "cost_ondemand": cost_od,
                    "scaling_action": scaling_action,
                }
            )

        return pd.DataFrame(rows)

    # ── Static-peak policy ────────────────────────────────────────────────────

    def allocate_static_peak(
        self,
        demand_series,
        train_peak: float,
    ) -> pd.DataFrame:
        """
        Over-provision to 110 % of training peak; all On-Demand.

        Parameters
        ----------
        demand_series : array-like of vCPU demand.
        train_peak    : maximum demand observed in training data.

        Returns
        -------
        pd.DataFrame (same schema as allocate_proposed).
        """
        series = np.asarray(demand_series, dtype=float)
        n = len(series)
        cap = math.ceil(1.1 * train_peak)

        rows = []
        for t in range(n):
            eff_cap = cap
            sla_viol = bool(series[t] > eff_cap)
            cost_od = cap * PRICE_OD * STEP_HOURS
            rows.append(
                {
                    "step": t,
                    "demand": float(series[t]),
                    "forecast": float(series[t]),
                    "target_cap": cap,
                    "reserved": 0,
                    "spot": 0,
                    "ondemand": cap,
                    "interrupted": 0,
                    "effective_cap": eff_cap,
                    "sla_violation": sla_viol,
                    "cost_step": cost_od,
                    "cost_reserved": 0.0,
                    "cost_spot": 0.0,
                    "cost_ondemand": cost_od,
                    "scaling_action": 0,  # no scaling changes
                }
            )
        return pd.DataFrame(rows)

    # ── HPA policy ────────────────────────────────────────────────────────────

    def allocate_hpa(
        self,
        demand_series,
        target_util: float = 0.8,
    ) -> pd.DataFrame:
        """
        Kubernetes HPA-like reactive scaling: cap = ceil(demand / target_util).

        Parameters
        ----------
        demand_series : array-like of vCPU demand.
        target_util   : target utilization ratio (0 < target_util ≤ 1).

        Returns
        -------
        pd.DataFrame (same schema as allocate_proposed).
        """
        series = np.asarray(demand_series, dtype=float)
        n = len(series)

        rows = []
        prev_cap = None
        for t in range(n):
            cap = math.ceil(series[t] / target_util)
            cap = max(cap, 1)
            eff_cap = cap
            sla_viol = bool(series[t] > eff_cap)
            cost_od = cap * PRICE_OD * STEP_HOURS
            scaling_action = 0 if (prev_cap is not None and cap == prev_cap) else 1
            prev_cap = cap
            rows.append(
                {
                    "step": t,
                    "demand": float(series[t]),
                    "forecast": float(series[t]),
                    "target_cap": cap,
                    "reserved": 0,
                    "spot": 0,
                    "ondemand": cap,
                    "interrupted": 0,
                    "effective_cap": eff_cap,
                    "sla_violation": sla_viol,
                    "cost_step": cost_od,
                    "cost_reserved": 0.0,
                    "cost_spot": 0.0,
                    "cost_ondemand": cost_od,
                    "scaling_action": scaling_action,
                }
            )
        return pd.DataFrame(rows)

    # ── Run all policies ──────────────────────────────────────────────────────

    def run_all_policies(
        self,
        demand_series,
        reserved_r: float,
        safety_delta: float,
        train_peak: float,
        forecaster=None,
        L: int = 2,
        seed: int = 42,
    ) -> dict:
        """
        Run all 6 research benchmark policies and return results with DataFrames and metrics.

        Parameters
        ----------
        demand_series : vCPU demand array.
        reserved_r    : reserved capacity for the proposed policy.
        safety_delta  : safety margin for the proposed policy.
        train_peak    : training-set peak for static-peak policy.
        forecaster    : WorkloadForecaster instance.
        L             : look-ahead horizon for proposed policy.
        seed          : RNG seed.

        Returns
        -------
        dict with 6 policies, each mapping to {"df": pd.DataFrame, "metrics": dict}
        """
        fc = forecaster or self.forecaster
        from utils.metrics import compute_simulation_metrics

        raw_policies = {
            "Static-Peak": self.allocate_static_peak(
                demand_series,
                train_peak=train_peak,
            ),
            "HPA-60%": self.allocate_hpa(
                demand_series,
                target_util=0.60,
            ),
            "HPA-80%": self.allocate_hpa(
                demand_series,
                target_util=0.80,
            ),
            "No-Forecast": self.allocate_proposed(
                demand_series,
                reserved_r=reserved_r,
                safety_delta=safety_delta,
                L=L,
                use_forecast=False,
                use_spot=True,
                seed=seed,
                forecaster=fc,
            ),
            "No-Spot": self.allocate_proposed(
                demand_series,
                reserved_r=reserved_r,
                safety_delta=safety_delta,
                L=L,
                use_forecast=True,
                use_spot=False,
                seed=seed,
                forecaster=fc,
            ),
            "ML+Opt (Proposed)": self.allocate_proposed(
                demand_series,
                reserved_r=reserved_r,
                safety_delta=safety_delta,
                L=L,
                use_forecast=True,
                use_spot=True,
                seed=seed,
                forecaster=fc,
            ),
        }

        return {
            name: {
                "df": df,
                "metrics": compute_simulation_metrics(df),
            }
            for name, df in raw_policies.items()
        }
