"""
WorkloadForecaster: ML-based vCPU demand forecasting using
HistGradientBoostingRegressor with lag + temporal features.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Tuple

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ── Paths ──────────────────────────────────────────────────────────────────────
_SAVE_DIR = Path(__file__).parent / "saved"
_MODEL_PATH = _SAVE_DIR / "workload_model.joblib"
_METRICS_PATH = _SAVE_DIR / "metrics.json"

NUM_LAGS = 12  # 12 × 5-min = 1 hour of look-back


class WorkloadForecaster:
    """
    Forecasts future vCPU demand using gradient-boosted regression.

    Feature vector (17 features per sample):
        [lag_1 … lag_12,
         sin_hour, cos_hour,
         sin_hour_L, cos_hour_L,
         day_of_week]
    """

    def __init__(self) -> None:
        self.model = HistGradientBoostingRegressor(
            max_iter=200,
            learning_rate=0.08,
            random_state=42,
        )
        self.is_fitted: bool = False
        self.safety_delta: float = 0.0
        self.reserved_r: float = 0.0
        self.last_metrics: dict = {}

    # ── Feature engineering ───────────────────────────────────────────────────

    def extract_features(
        self,
        demand_series: np.ndarray,
        L: int = 2,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Build (X, y) arrays chronologically without data leakage.

        Each sample at index t uses demand[t-NUM_LAGS : t] as lag features and
        targets demand[t+L] (the value L steps ahead).  The first valid t is
        NUM_LAGS and the last is len(demand_series) - L - 1.

        Parameters
        ----------
        demand_series : 1-D array of vCPU demand values.
        L             : Look-ahead horizon (steps).

        Returns
        -------
        X : (n_samples, 17) float array of features.
        y : (n_samples,)   float array of targets.
        """
        series = np.asarray(demand_series, dtype=float)
        n = len(series)

        rows_X, rows_y = [], []
        for t in range(NUM_LAGS, n - L):
            lags = series[t - NUM_LAGS : t]  # shape (12,)

            # Temporal features based on 5-min steps (288 steps / day)
            # step index → hour-of-day
            hour = (t % 288) * (24 / 288)  # fractional hours [0, 24)

            sin_h = math.sin(2 * math.pi * hour / 24)
            cos_h = math.cos(2 * math.pi * hour / 24)

            hour_L = ((t + L) % 288) * (24 / 288)
            sin_hL = math.sin(2 * math.pi * hour_L / 24)
            cos_hL = math.cos(2 * math.pi * hour_L / 24)

            day_of_week = (t // 288) % 7  # integer 0–6

            feat = np.concatenate(
                [lags, [sin_h, cos_h, sin_hL, cos_hL, day_of_week]]
            )  # 12 + 5 = 17 features

            rows_X.append(feat)
            rows_y.append(series[t + L])

        X = np.array(rows_X, dtype=float)
        y = np.array(rows_y, dtype=float)
        return X, y

    # ── Training ──────────────────────────────────────────────────────────────

    def fit(
        self,
        demand_series: np.ndarray,
        train_end_idx: int,
        val_end_idx: int,
        q: float = 0.999,
    ) -> dict:
        """
        Train on demand_series[:train_end_idx] and compute safety/reserved
        parameters from the validation split.

        Parameters
        ----------
        demand_series  : Full demand array.
        train_end_idx  : Exclusive end of training portion.
        val_end_idx    : Exclusive end of validation portion.
        q              : Quantile for safety_delta computation.

        Returns
        -------
        dict with keys: safety_delta, reserved_r, metrics (dict).
        """
        series = np.asarray(demand_series, dtype=float)

        # Build features for train+val in one pass (no leakage—targets only
        # use future values, so a sample can live in train even if it uses
        # lags from the train window).
        X_all, y_all = self.extract_features(series)

        # Offset: first valid t = NUM_LAGS, so sample index 0 corresponds to
        # series index NUM_LAGS.
        offset = NUM_LAGS  # first t

        # Train samples: target index (t + L) < train_end_idx
        # i.e. t < train_end_idx - L  → sample index < train_end_idx - L - offset
        # We keep it simple: use feature row index mapping.
        # Row i → t = offset + i; target is series[t + L] but we already
        # built y_all correctly. We just split by t.
        L_default = 2
        train_mask = np.array(
            [(offset + i + L_default) < train_end_idx for i in range(len(y_all))]
        )
        val_mask = np.array(
            [
                train_end_idx <= (offset + i + L_default) < val_end_idx
                for i in range(len(y_all))
            ]
        )

        X_train, y_train = X_all[train_mask], y_all[train_mask]
        X_val, y_val = X_all[val_mask], y_all[val_mask]

        self.model.fit(X_train, y_train)
        self.is_fitted = True

        # Validation residuals → safety delta
        val_pred = self.model.predict(X_val)
        val_residuals = y_val - val_pred
        self.safety_delta = float(np.quantile(np.abs(val_residuals), q))

        # Reserved capacity from 25th percentile of training demand
        train_demand = series[:train_end_idx]
        self.reserved_r = float(np.percentile(train_demand, 25))

        # Metrics on validation set
        metrics = self.evaluate(y_val, val_pred)
        self.last_metrics = metrics

        # Persist to disk
        self._save(metrics)

        return {
            "safety_delta": self.safety_delta,
            "reserved_r": self.reserved_r,
            "metrics": metrics,
        }

    # ── Inference ─────────────────────────────────────────────────────────────

    def predict_next(
        self,
        demand_series: np.ndarray,
        L: int = 2,
    ) -> float:
        """
        Predict the vCPU demand L steps ahead using the latest available data.

        Parameters
        ----------
        demand_series : Full history array (must have ≥ NUM_LAGS values).
        L             : Look-ahead horizon.

        Returns
        -------
        Predicted vCPU count (float).
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() or load() first.")

        series = np.asarray(demand_series, dtype=float)
        t = len(series)  # current time index (we want to predict t + L)

        if t < NUM_LAGS:
            raise ValueError(
                f"Need at least {NUM_LAGS} observations; got {t}."
            )

        lags = series[-NUM_LAGS:]

        hour = (t % 288) * (24 / 288)
        sin_h = math.sin(2 * math.pi * hour / 24)
        cos_h = math.cos(2 * math.pi * hour / 24)

        hour_L = ((t + L) % 288) * (24 / 288)
        sin_hL = math.sin(2 * math.pi * hour_L / 24)
        cos_hL = math.cos(2 * math.pi * hour_L / 24)

        day_of_week = (t // 288) % 7

        feat = np.concatenate(
            [lags, [sin_h, cos_h, sin_hL, cos_hL, day_of_week]]
        ).reshape(1, -1)

        return float(self.model.predict(feat)[0])

    # ── Evaluation ────────────────────────────────────────────────────────────

    @staticmethod
    def evaluate(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
        """
        Compute regression metrics.

        Returns
        -------
        dict with keys: mae, rmse, mape, r2.
        """
        y_true = np.asarray(y_true, dtype=float)
        y_pred = np.asarray(y_pred, dtype=float)

        mae = float(mean_absolute_error(y_true, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))

        # Avoid division by zero in MAPE
        nonzero = y_true != 0
        if nonzero.any():
            mape = float(
                np.mean(np.abs((y_true[nonzero] - y_pred[nonzero]) / y_true[nonzero]))
                * 100
            )
        else:
            mape = float("nan")

        r2 = float(r2_score(y_true, y_pred))
        return {"mae": mae, "rmse": rmse, "mape": mape, "r2": r2}

    # ── Persistence ───────────────────────────────────────────────────────────

    def _save(self, metrics: dict) -> None:
        """Persist model and metrics to disk."""
        _SAVE_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, _MODEL_PATH)
        with open(_METRICS_PATH, "w") as f:
            json.dump(
                {
                    "metrics": metrics,
                    "safety_delta": self.safety_delta,
                    "reserved_r": self.reserved_r,
                },
                f,
                indent=2,
            )

    def save(self) -> None:
        """Public save interface."""
        self._save(self.last_metrics)

    def load(self) -> None:
        """Load a previously saved model and parameters from disk."""
        if not _MODEL_PATH.exists():
            raise FileNotFoundError(f"No saved model at {_MODEL_PATH}")
        self.model = joblib.load(_MODEL_PATH)
        self.is_fitted = True
        if _METRICS_PATH.exists():
            with open(_METRICS_PATH) as f:
                data = json.load(f)
            self.safety_delta = data.get("safety_delta", 0.0)
            self.reserved_r = data.get("reserved_r", 0.0)
            self.last_metrics = data.get("metrics", {})
