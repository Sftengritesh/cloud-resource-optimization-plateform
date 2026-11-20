import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Resource Allocation", page_icon="☁️", layout="wide")

st.title("⚙️ Resource Allocation")
st.markdown("Detailed breakdown of how the proposed ML+Optimization policy allocates cloud resources.")

sim_ran = st.session_state.get("sim_ran", False)
sim_results = st.session_state.get("sim_results", {})
dataset_info = st.session_state.get("dataset_info", {})

if not sim_ran or not sim_results:
    st.info("⚡ Run simulation first — go to **Dataset & Configuration** to generate data and run policies.")
    st.stop()

# ── Identify proposed policy ──────────────────────────────────────────────────
proposed_key = next(
    (k for k in sim_results if "ML" in k or "Opt" in k or "Proposed" in k),
    list(sim_results.keys())[-1]
)
sim_df: pd.DataFrame = sim_results[proposed_key]["df"]
metrics = sim_results[proposed_key]["metrics"]

# ── 3-column Summary ──────────────────────────────────────────────────────────
st.subheader("📊 Allocation Summary — Proposed Method")
col1, col2, col3 = st.columns(3)

reserved_r = dataset_info.get("reserved_r", sim_df["reserved"].iloc[0] if "reserved" in sim_df.columns else 0)
avg_spot = sim_df["spot"].mean() if "spot" in sim_df.columns else 0.0
avg_od = sim_df["ondemand"].mean() if "ondemand" in sim_df.columns else 0.0

col1.metric("🏦 Reserved vCPU (constant)", f"{reserved_r:.1f}")
col2.metric("⚡ Avg Spot vCPU", f"{avg_spot:.1f}")
col3.metric("🖥️ Avg On-Demand vCPU", f"{avg_od:.1f}")

st.divider()

# ── Stacked Area Chart ────────────────────────────────────────────────────────
st.subheader("📈 Resource Allocation Over Time (Stacked)")

steps = sim_df["step"].values if "step" in sim_df.columns else np.arange(len(sim_df))

fig_area = go.Figure()

# Stacked areas: reserved → spot → ondemand
if "reserved" in sim_df.columns:
    fig_area.add_trace(go.Scatter(
        x=steps, y=sim_df["reserved"],
        name="Reserved vCPU",
        stackgroup="one",
        line=dict(color="#1a73e8"),
        fillcolor="rgba(26,115,232,0.55)",
        mode="lines",
    ))
if "spot" in sim_df.columns:
    fig_area.add_trace(go.Scatter(
        x=steps, y=sim_df["spot"],
        name="Spot vCPU",
        stackgroup="one",
        line=dict(color="#fbbc04"),
        fillcolor="rgba(251,188,4,0.55)",
        mode="lines",
    ))
if "ondemand" in sim_df.columns:
    fig_area.add_trace(go.Scatter(
        x=steps, y=sim_df["ondemand"],
        name="On-Demand vCPU",
        stackgroup="one",
        line=dict(color="#ea4335"),
        fillcolor="rgba(234,67,53,0.55)",
        mode="lines",
    ))

# Demand overlay (not stacked)
if "demand" in sim_df.columns:
    fig_area.add_trace(go.Scatter(
        x=steps, y=sim_df["demand"],
        name="Actual Demand",
        line=dict(color="#ffffff", width=2, dash="dash"),
        mode="lines",
        stackgroup=None,
    ))

fig_area.update_layout(
    yaxis_title="vCPU",
    xaxis_title="Simulation Step",
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
    height=420,
    margin=dict(l=0, r=0, t=40, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
    hovermode="x unified",
)
st.plotly_chart(fig_area, use_container_width=True)

st.divider()

# ── Effective Cap vs Demand ───────────────────────────────────────────────────
st.subheader("🎯 Effective Capacity vs Demand")

fig_cap = go.Figure()
if "demand" in sim_df.columns:
    fig_cap.add_trace(go.Scatter(
        x=steps, y=sim_df["demand"],
        name="Demand", line=dict(color="#00bfff", width=1.5)
    ))
if "effective_cap" in sim_df.columns:
    fig_cap.add_trace(go.Scatter(
        x=steps, y=sim_df["effective_cap"],
        name="Effective Capacity", line=dict(color="#32cd32", width=1.5, dash="dot")
    ))
if "target_cap" in sim_df.columns:
    fig_cap.add_trace(go.Scatter(
        x=steps, y=sim_df["target_cap"],
        name="Target Capacity", line=dict(color="#ffa500", width=1, dash="dash")
    ))

# Highlight SLA violations
if "sla_violation" in sim_df.columns:
    viol_steps = sim_df[sim_df["sla_violation"] == True]
    if not viol_steps.empty:
        fig_cap.add_trace(go.Scatter(
            x=viol_steps["step"] if "step" in viol_steps.columns else viol_steps.index,
            y=viol_steps["demand"],
            name="SLA Violation",
            mode="markers",
            marker=dict(color="red", size=5, symbol="x"),
        ))

fig_cap.update_layout(
    yaxis_title="vCPU",
    xaxis_title="Step",
    legend=dict(orientation="h"),
    height=350,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_cap, use_container_width=True)

st.divider()

# ── Data Table ───────────────────────────────────────────────────────────────
st.subheader("📋 Raw Allocation Data — First 50 Steps")

display_cols = [c for c in [
    "step", "demand", "forecast", "target_cap",
    "reserved", "spot", "ondemand", "interrupted",
    "effective_cap", "sla_violation", "cost_step",
    "cost_reserved", "cost_spot", "cost_ondemand", "scaling_action"
] if c in sim_df.columns]

st.dataframe(
    sim_df[display_cols].head(50).style.format({
        c: "{:.3f}" for c in display_cols
        if sim_df[c].dtype in [float, "float64"] and c not in ["sla_violation", "scaling_action", "interrupted", "step"]
    }),
    use_container_width=True,
)
