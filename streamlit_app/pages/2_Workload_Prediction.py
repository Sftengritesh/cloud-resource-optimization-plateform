import streamlit as st
import plotly.graph_objects as go
import numpy as np
import sys, os

st.set_page_config(page_title="Workload Forecasting", page_icon="☁️", layout="wide")

# Allow imports from app root
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.forecasting import WorkloadForecaster
from simulation.workload_generator import generate_azure_trace, generate_synthetic
from utils.metrics import compute_forecast_metrics

st.title("🔮 Workload Forecasting")
st.markdown("ML-based demand forecasting with safety margin for robust capacity planning.")

# ── Check session state ───────────────────────────────────────────────────────
forecaster: WorkloadForecaster = st.session_state.get("forecaster", None)
forecast_metrics = st.session_state.get("forecast_metrics", {})
demand_series = st.session_state.get("demand_series", None)
dataset_info = st.session_state.get("dataset_info", {})

if forecaster is None or demand_series is None:
    st.info("⚡ No model trained yet. Go to **Dataset & Configuration** to generate data and train the model.")

    # Retrain button even without data
    if st.button("🔁 Retrain Model (Azure Synthetic)"):
        with st.spinner("Generating data and training model…"):
            df = generate_azure_trace()
            demand_series = df["demand_vcpu"].values
            train_end = int(len(demand_series) * 0.5)
            val_end = int(len(demand_series) * 0.75)
            forecaster = WorkloadForecaster()
            fit_result = forecaster.fit(demand_series, train_end, val_end)
            st.session_state["forecaster"] = forecaster
            st.session_state["forecast_metrics"] = fit_result
            st.session_state["demand_series"] = demand_series
            st.session_state["dataset_info"] = {
                "name": "Azure Functions 2019 (Synthetic)",
                "n_steps": len(demand_series),
                "train_end": train_end,
                "val_end": val_end,
                "reserved_r": fit_result.get("reserved_r", 0),
                "safety_delta": fit_result.get("safety_delta", 0),
                "train_peak": float(np.max(demand_series[:train_end])),
            }
            forecast_metrics = fit_result
            st.success("Model trained!")
            st.rerun()
    st.stop()

# ── Reconstruct predictions on validation/test set ───────────────────────────
train_end = dataset_info.get("train_end", int(len(demand_series) * 0.5))
val_end = dataset_info.get("val_end", int(len(demand_series) * 0.75))

try:
    X, y = forecaster.extract_features(demand_series)
    y_pred_all = forecaster.model.predict(X)

    # Align indices: extract_features drops first 12 (max_lag) rows
    max_lag = 12
    aligned_start = max_lag
    steps = np.arange(aligned_start, aligned_start + len(y))

    # Pick val+test portion for display
    display_mask = steps >= train_end
    y_true_disp = y[display_mask]
    y_pred_disp = y_pred_all[display_mask]
    steps_disp = steps[display_mask]
except Exception as e:
    st.error(f"Error generating predictions: {e}")
    st.stop()

# ── KPI Metrics Row ───────────────────────────────────────────────────────────
st.subheader("📊 Forecast Quality Metrics")
col1, col2, col3, col4 = st.columns(4)

mae = forecast_metrics.get("mae", compute_forecast_metrics(y_true_disp, y_pred_disp).get("mae", 0))
rmse = forecast_metrics.get("rmse", compute_forecast_metrics(y_true_disp, y_pred_disp).get("rmse", 0))
mape = forecast_metrics.get("mape", compute_forecast_metrics(y_true_disp, y_pred_disp).get("mape", 0))
safety_delta = dataset_info.get("safety_delta", forecast_metrics.get("safety_delta", 0))

col1.metric("MAE", f"{mae:.3f} vCPU")
col2.metric("RMSE", f"{rmse:.3f} vCPU")
col3.metric("MAPE", f"{mape:.2f}%")
col4.metric("Safety Delta (δ)", f"{safety_delta:.3f} vCPU", help="99.9th percentile of absolute validation residuals")

st.divider()

# ── Actual vs Predicted Chart ─────────────────────────────────────────────────
st.subheader("📈 Actual vs Predicted Demand")

fig_pred = go.Figure()
fig_pred.add_trace(go.Scatter(
    x=steps_disp, y=y_true_disp,
    name="Actual Demand",
    line=dict(color="#00bfff", width=1.5),
    mode="lines"
))
fig_pred.add_trace(go.Scatter(
    x=steps_disp, y=y_pred_disp,
    name="Predicted Demand",
    line=dict(color="#ff6b6b", width=1.5, dash="dot"),
    mode="lines"
))
# Safety band
fig_pred.add_trace(go.Scatter(
    x=np.concatenate([steps_disp, steps_disp[::-1]]),
    y=np.concatenate([y_pred_disp + safety_delta, (y_pred_disp)[::-1]]),
    fill="toself",
    fillcolor="rgba(255,165,0,0.15)",
    line=dict(color="rgba(255,165,0,0)"),
    name="Safety Margin (δ)",
    showlegend=True,
))

# Mark train/val boundary
fig_pred.add_vline(x=train_end, line_dash="dash", line_color="yellow", annotation_text="Train End", annotation_position="top right")
fig_pred.add_vline(x=val_end, line_dash="dash", line_color="lime", annotation_text="Val End", annotation_position="top right")

fig_pred.update_layout(
    yaxis_title="Demand (vCPU)",
    xaxis_title="Step",
    legend=dict(orientation="h"),
    height=400,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_pred, use_container_width=True)

# ── Forecast Error Chart ──────────────────────────────────────────────────────
st.subheader("📉 Forecast Error (Actual − Predicted)")

errors = y_true_disp - y_pred_disp
fig_err = go.Figure()
fig_err.add_trace(go.Scatter(
    x=steps_disp, y=errors,
    name="Error",
    line=dict(color="#ffa500", width=1),
    mode="lines",
))
fig_err.add_hline(y=0, line_dash="dash", line_color="gray")
fig_err.add_hline(y=safety_delta, line_dash="dot", line_color="red", annotation_text=f"+δ={safety_delta:.2f}")
fig_err.add_hline(y=-safety_delta, line_dash="dot", line_color="red", annotation_text=f"-δ")

fig_err.update_layout(
    yaxis_title="Error (vCPU)",
    xaxis_title="Step",
    height=280,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_err, use_container_width=True)

st.divider()

# ── Safety Margin Explanation ─────────────────────────────────────────────────
st.subheader("🛡️ Safety Margin Methodology")
st.markdown(f"""
The **safety delta (δ = {safety_delta:.3f} vCPU)** is derived from the **99.9th percentile** of absolute forecast
residuals on the validation set:

> **δ = Quantile₀.₉₉₉(|actual − predicted|)**

The effective capacity target at step *t* is:

> **target\_cap(t) = ⌈ forecast(t+L) + δ ⌉**

This ensures that even in worst-case forecast error situations, demand is still covered with
99.9% statistical confidence — preventing SLA violations without over-provisioning.

The **reserved vCPU** baseline is set to the **25th percentile** of training demand (≈ {dataset_info.get('reserved_r', 0):.1f} vCPU),
covering predictable base load cheaply via reserved instances.
""")

# ── Retrain Button ────────────────────────────────────────────────────────────
st.divider()
st.subheader("🔁 Retrain Model")
seed_input = st.number_input("Synthetic seed (if applicable)", min_value=0, max_value=100, value=42)

if st.button("🔁 Retrain Model Now"):
    with st.spinner("Retraining…"):
        ds_name = dataset_info.get("name", "Azure Functions 2019 (Synthetic)")
        if "Upload" in ds_name:
            st.warning("Re-upload CSV to retrain on custom data.")
        else:
            seed_val = int(seed_input)
            df = generate_azure_trace() if seed_val == 42 else generate_synthetic(seed=seed_val)
            demand_arr = df["demand_vcpu"].values
            train_end_new = int(len(demand_arr) * 0.5)
            val_end_new = int(len(demand_arr) * 0.75)
            new_fc = WorkloadForecaster()
            fit_res = new_fc.fit(demand_arr, train_end_new, val_end_new)
            st.session_state["forecaster"] = new_fc
            st.session_state["forecast_metrics"] = fit_res
            st.session_state["demand_series"] = demand_arr
            st.session_state["dataset_info"].update({
                "train_end": train_end_new,
                "val_end": val_end_new,
                "reserved_r": fit_res.get("reserved_r", 0),
                "safety_delta": fit_res.get("safety_delta", 0),
                "train_peak": float(np.max(demand_arr[:train_end_new])),
            })
            st.success("✅ Model retrained successfully!")
            st.rerun()
