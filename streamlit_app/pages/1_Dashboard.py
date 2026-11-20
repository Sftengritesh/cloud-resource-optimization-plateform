import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="Executive Dashboard", page_icon="☁️", layout="wide")

st.title("☁️ Executive Dashboard")
st.markdown("**AI-based Cloud Resource Optimization Platform** — Real-time overview of cost savings and performance.")

sim_ran = st.session_state.get("sim_ran", False)
sim_results = st.session_state.get("sim_results", {})
dataset_info = st.session_state.get("dataset_info", {})

if not sim_ran or not sim_results:
    st.info("⚡ Run simulation first — go to **Dataset & Configuration** to generate data and run policies.")
    st.stop()

# ── Identify proposed and baseline policies ───────────────────────────────────
proposed_key = next((k for k in sim_results if "ML" in k or "Opt" in k or "Proposed" in k), list(sim_results.keys())[-1])
hpa80_key = next((k for k in sim_results if "HPA-80" in k or "HPA_80" in k or "hpa_80" in k.lower()), None)

proposed_metrics = sim_results[proposed_key]["metrics"]
proposed_df = sim_results[proposed_key]["df"]

# ── KPI Row ───────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

total_cost = proposed_metrics.get("total_cost", 0.0)
col1.metric("💰 Total Cost (ML+Opt)", f"${total_cost:,.2f}", help="Total cost for the proposed ML+Optimization policy")

if hpa80_key:
    hpa80_cost = sim_results[hpa80_key]["metrics"].get("total_cost", 0.0)
    savings = hpa80_cost - total_cost
    savings_pct = (savings / hpa80_cost * 100) if hpa80_cost else 0
    col2.metric("📉 Savings vs HPA-80%", f"${savings:,.2f}", delta=f"{savings_pct:.1f}% saved")
else:
    col2.metric("📉 Savings vs HPA-80%", "N/A")

avg_util = proposed_metrics.get("avg_utilization", 0.0)
col3.metric("⚙️ Avg Resource Utilization", f"{avg_util:.1f}%")

sla_viol = proposed_metrics.get("sla_viol_pct", 0.0)
col4.metric("🚨 SLA Violation %", f"{sla_viol:.2f}%", delta=f"{sla_viol:.2f}%", delta_color="inverse")

st.divider()

# ── Proposed Method Time-Series ───────────────────────────────────────────────
st.subheader(f"📈 Proposed Method ({proposed_key}) — Step-by-Step View")

fig_ts = go.Figure()
steps = proposed_df["step"] if "step" in proposed_df.columns else np.arange(len(proposed_df))

if "demand" in proposed_df.columns:
    fig_ts.add_trace(go.Scatter(x=steps, y=proposed_df["demand"], name="Demand (vCPU)", line=dict(color="#00bfff", width=1.5)))
if "effective_cap" in proposed_df.columns:
    fig_ts.add_trace(go.Scatter(x=steps, y=proposed_df["effective_cap"], name="Effective Capacity", line=dict(color="#32cd32", width=1.5, dash="dash")))
if "cost_step" in proposed_df.columns:
    fig_ts.add_trace(go.Scatter(x=steps, y=proposed_df["cost_step"], name="Cost/Step ($)", line=dict(color="#ffa500", width=1), yaxis="y2"))

fig_ts.update_layout(
    yaxis=dict(title="vCPU"),
    yaxis2=dict(title="Cost/Step ($)", overlaying="y", side="right"),
    legend=dict(orientation="h"),
    height=380,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_ts, use_container_width=True)

st.divider()

# ── Cost Comparison Bar Chart ─────────────────────────────────────────────────
st.subheader("💲 Total Cost by Policy")

policy_names = list(sim_results.keys())
costs = [sim_results[p]["metrics"].get("total_cost", 0) for p in policy_names]
colors = ["#4CAF50" if p == proposed_key else "#5b9bd5" for p in policy_names]

fig_bar = go.Figure(go.Bar(
    x=policy_names,
    y=costs,
    marker_color=colors,
    text=[f"${c:,.1f}" for c in costs],
    textposition="outside",
))
fig_bar.update_layout(
    yaxis_title="Total Cost (USD)",
    height=350,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# ── Scaling Actions Per Policy ────────────────────────────────────────────────
st.subheader("🔀 Scaling Actions Count by Policy")

scaling = [sim_results[p]["metrics"].get("scaling_actions", 0) for p in policy_names]

fig_scale = go.Figure(go.Bar(
    x=policy_names,
    y=scaling,
    marker_color="#9b59b6",
    text=scaling,
    textposition="outside",
))
fig_scale.update_layout(
    yaxis_title="Scaling Actions",
    height=300,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_scale, use_container_width=True)

# ── Footer info ───────────────────────────────────────────────────────────────
if dataset_info:
    st.caption(
        f"Dataset: **{dataset_info.get('name','—')}** | "
        f"Steps: **{dataset_info.get('n_steps','—')}** | "
        f"Reserved vCPU: **{dataset_info.get('reserved_r', 0):.1f}** | "
        f"Safety δ: **{dataset_info.get('safety_delta', 0):.2f}**"
    )
