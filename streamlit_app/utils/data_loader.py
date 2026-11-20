"""
Data loading and preprocessing utilities for vCPU demand datasets.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Union

import numpy as np
import pandas as pd

# Column name candidates for demand detection (priority order)
_DEMAND_CANDIDATES = [
    "demand_vcpu",
    "demand",
    "vcpu",
    "cpu",
    "load",
    "utilization",
    "value",
]


# ── CSV loader ────────────────────────────────────────────────────────────────

def load_csv(
    filepath_or_buffer: Union[str, Path, io.IOBase],
) -> pd.DataFrame:
    """
    Load a CSV file and perform basic validation.

    Validation checks
    -----------------
    * File is not empty.
    * At least one numeric column exists.
    * Timestamps (if present) are parsed to datetime.

    Parameters
    ----------
    filepath_or_buffer : Path string, Path object, or file-like object.

    Returns
    -------
    pd.DataFrame (validated, timestamps parsed where possible).

    Raises
    ------
    ValueError : If the file is empty or contains no numeric columns.
    """
    df = pd.read_csv(filepath_or_buffer)

    if df.empty:
        raise ValueError("Loaded CSV is empty.")

    # Attempt to parse a timestamp column
    for col in df.columns:
        if col.lower() in {"timestamp", "time", "datetime", "date"}:
            try:
                df[col] = pd.to_datetime(df[col])
            except Exception:
                pass  # leave as-is if parsing fails

    # Ensure at least one numeric column
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        raise ValueError(
            "CSV contains no numeric columns. Cannot extract demand values."
        )

    return df


# ── Demand normalisation ───────────────────────────────────────────────────────

def normalize_demand(
    series: Union[np.ndarray, pd.Series],
    train_end_idx: int,
    target_mean: float = 120.0,
) -> np.ndarray:
    """
    Shift the entire demand series so that the training-portion mean equals
    ``target_mean``.  Only the training slice is used to compute the shift to
    prevent leakage.

    Parameters
    ----------
    series        : Raw demand values (1-D).
    train_end_idx : Exclusive end index of the training portion.
    target_mean   : Desired mean of the training portion after normalisation.

    Returns
    -------
    np.ndarray of the same length as ``series``, clipped to ≥ 0.
    """
    arr = np.asarray(series, dtype=float)
    if train_end_idx <= 0 or train_end_idx > len(arr):
        raise ValueError(
            f"train_end_idx={train_end_idx} is out of range for series of "
            f"length {len(arr)}."
        )

    train_mean = arr[:train_end_idx].mean()
    if train_mean == 0:
        raise ValueError("Training portion mean is zero; cannot normalise.")

    # Additive shift so that train mean matches target_mean
    shift = target_mean - train_mean
    normalised = arr + shift
    return np.maximum(normalised, 0.0)


# ── Demand column detection ────────────────────────────────────────────────────

def detect_demand_column(df: pd.DataFrame) -> str:
    """
    Identify the most likely vCPU demand column in a DataFrame.

    Strategy
    --------
    1. Check for columns whose lowercase name matches a known candidate list
       (in priority order).
    2. Fall back to the numeric column with the highest mean value
       (heuristic: demand is typically a large-valued metric).

    Parameters
    ----------
    df : Input DataFrame.

    Returns
    -------
    Column name (str).

    Raises
    ------
    ValueError : If no suitable column is found.
    """
    lower_map = {col.lower(): col for col in df.columns}

    # Priority-based name matching
    for candidate in _DEMAND_CANDIDATES:
        if candidate in lower_map:
            return lower_map[candidate]

    # Partial-match fallback (e.g. "cpu_demand_vcpu")
    for candidate in _DEMAND_CANDIDATES:
        for col_lower, col_orig in lower_map.items():
            if candidate in col_lower and df[col_orig].dtype in [
                np.float64, np.float32, np.int64, np.int32,
            ]:
                return col_orig

    # Last resort: numeric column with highest mean
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        raise ValueError("No numeric columns found in DataFrame.")

    best = max(numeric_cols, key=lambda c: df[c].mean())
    return best
