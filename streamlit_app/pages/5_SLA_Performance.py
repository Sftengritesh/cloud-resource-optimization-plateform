import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

st.set_page_config(page_title="SLA & Performance", page_icon="☁️", layout="wide")

st.title("🚦 SLA & Performance")
st.markdown("Service Level Agreement compliance and performance metrics across all allocation policies.")

sim_ran = st.session_state.get("sim_ran", False)
sim_results = st.session_state.get("sim_results", {})

if not sim_ran or not sim_results:
    st.info("⚡ Run simulation first — go to **Dataset & Configuration** to generate data and run policies.")
    st.stop()

# ── Identify proposed policy ──────────────────────────────────────────────────
proposed_key = next(
    (k for k in sim_results if "ML" in k or "Opt" in k or "Proposed" in k),
    list(sim_results.keys())[-1]
)
proposed_df: pd.DataFrame = sim_results[proposed_key]["df"]
proposed_metrics = sim_results[proposed_key]["metrics"]

# ── 4 KPI Cards ───────────────────────────────────────────────────────────────
st.subheader(f"📊 SLA KPIs — Proposed Method ({proposed_key})")

col1, col2, col3, col4 = st.columns(4)

sla_pct = proposed_metrics.get("sla_viol_pct", 0.0)
unmet = proposed_metrics.get("unmet_demand_vcpu", 0.0)
spot_int = proposed_metrics.get("spot_interruptions", 0)
avg_util = proposed_metrics.get("avg_utilization", 0.0)

col1.metric(
    "🚨 SLA Violation %",
    f"{sla_pct:.2f}%",
    delta=f"{sla_pct:.2f}%",
    delta_color="inverse",
    help="Fraction of steps where demand exceeded effective capacity"
)
col2.metric(
    "📉 Unmet Demand",
    f"{unmet:.1f} vCPU",
    help="Total vCPU·steps where demand exceeded capacity"
)
col3.metric(
    "⚡ Spot Interruptions",
    f"{spot_int}",
    help="Number of spot instance interruptions during simulation"
)
col4.metric(
    "⚙️ Avg Utilization",
    f"{avg_util:.1f}%",
    help="Average (demand / effective_capacity) across all steps"
)

st.divider()

# ── SLA Violation Highlight Chart ─────────────────────────────────────────────
st.subheader("📈 Demand vs Capacity — SLA Violations Highlighted")

steps = proposed_df["step"].values if "step" in proposed_df.columns else np.arange(len(proposed_df))

fig_sla = go.Figure()

if "demand" in proposed_df.columns:
    fig_sla.add_trace(go.Scatter(
        x=steps, y=proposed_df["demand"],
        name="Demand (vCPU)",
        line=dict(color="#00bfff", width=1.5),
    ))

if "effective_cap" in proposed_df.columns:
    fig_sla.add_trace(go.Scatter(
        x=steps, y=proposed_df["effective_cap"],
        name="Effective Capacity",
        line=dict(color="#32cd32", width=1.5, dash="dash"),
    ))

# Shade SLA violation regions
if "sla_violation" in proposed_df.columns:
    viol_mask = proposed_df["sla_violation"].astype(bool)
    viol_df = proposed_df[viol_mask]

    if not viol_df.empty:
        viol_steps = viol_df["step"].values if "step" in viol_df.columns else viol_df.index.values
        # Scatter markers at demand level
        fig_sla.add_trace(go.Scatter(
            x=viol_steps,
            y=viol_df["demand"].values,
            name="SLA Violation",
            mode="markers",
            marker=dict(color="#ff4444", size=6, symbol="x"),
        ))

        # Filled region between demand and capacity at violation steps
        if "effective_cap" in viol_df.columns:
            fig_sla.add_trace(go.Scatter(
                x=np.concatenate([viol_steps, viol_steps[::-1]]),
                y=np.concatenate([
                    viol_df["demand"].values,
                    viol_df["effective_cap"].values[::-1]
                ]),
                fill="toself",
                fillcolor="rgba(255,68,68,0.20)",
                line=dict(color="rgba(255,68,68,0)"),
                name="Unmet Demand Region",
                showlegend=True,
            ))

fig_sla.update_layout(
    yaxis_title="vCPU",
    xaxis_title="Simulation Step",
    legend=dict(orientation="h"),
    height=420,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
    hovermode="x unified",
)
st.plotly_chart(fig_sla, use_container_width=True)

st.divider()

# ── SLA Metrics Table — All Policies ─────────────────────────────────────────
st.subheader("📋 SLA Metrics — All Policies")

sla_rows = []
for pname, pdata in sim_results.items():
    m = pdata["metrics"]
    sla_rows.append({
        "Policy": pname,
        "SLA Violation (%)": round(m.get("sla_viol_pct", 0), 2),
        "Unmet Demand (vCPU)": round(m.get("unmet_demand_vcpu", 0), 1),
        "Spot Interruptions": int(m.get("spot_interruptions", 0)),
        "Avg Utilization (%)": round(m.get("avg_utilization", 0), 1),
        "Scaling Actions": int(m.get("scaling_actions", 0)),
        "Total Cost ($)": round(m.get("total_cost", 0), 2),
    })

df_sla = pd.DataFrame(sla_rows).sort_values("SLA Violation (%)")

st.dataframe(
    df_sla.style.highlight_min(
        subset=["SLA Violation (%)", "Unmet Demand (vCPU)"],
        color="#1b4332"
    ).format({
        "SLA Violation (%)": "{:.2f}%",
        "Unmet Demand (vCPU)": "{:.1f}",
        "Avg Utilization (%)": "{:.1f}%",
        "Total Cost ($)": "${:,.2f}",
    }),
    use_container_width=True,
    hide_index=True,
)

# ── SLA Bar Chart ─────────────────────────────────────────────────────────────
st.subheader("📊 SLA Violation % by Policy")

policy_names = [r["Policy"] for r in sla_rows]
sla_vals = [r["SLA Violation (%)"] for r in sla_rows]
colors_sla = ["#4CAF50" if p == proposed_key else "#e74c3c" for p in policy_names]

fig_sla_bar = go.Figure(go.Bar(
    x=policy_names,
    y=sla_vals,
    marker_color=colors_sla,
    text=[f"{v:.2f}%" for v in sla_vals],
    textposition="outside",
))
fig_sla_bar.update_layout(
    yaxis_title="SLA Violation (%)",
    height=320,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_sla_bar, use_container_width=True)
