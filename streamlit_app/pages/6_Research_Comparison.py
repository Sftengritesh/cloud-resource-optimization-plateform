import streamlit as st
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Research Comparison", page_icon="☁️", layout="wide")

st.title("📚 Research Comparison")
st.markdown("Side-by-side comparison of paper reference values (real Azure trace) versus simulation results.")

# ── Paper Reference Values (hardcoded from paper) ─────────────────────────────
PAPER_RESULTS = {
    "Static-Peak": {"cost": 1441.4, "sla": 0.20},
    "HPA-60%":     {"cost": 1564.0, "sla": 0.05},
    "HPA-80%":     {"cost": 1173.8, "sla": 0.10},
    "No-Forecast":  {"cost":  699.4, "sla": 1.71},
    "No-Spot":      {"cost":  759.1, "sla": 0.50},
    "ML+Opt":       {"cost":  701.8, "sla": 0.51},
}

POLICY_ORDER = ["Static-Peak", "HPA-60%", "HPA-80%", "No-Forecast", "No-Spot", "ML+Opt"]

# ── Methodology Explanation ───────────────────────────────────────────────────
with st.expander("📖 Methodology & Paper Context", expanded=True):
    st.markdown("""
    ### Source Paper
    > *"ML-Based Cloud Resource Optimization with Spot Instances and Reserved Capacity"*  
    > Results obtained on **real Azure Functions 2019 trace** (14-day, 5-min granularity, ~120 vCPU mean demand).

    ### Policies Evaluated
    | Policy | Description |
    |--------|-------------|
    | **Static-Peak** | Fixed capacity at 110% of training peak — baseline over-provisioner |
    | **HPA-60%** | Kubernetes HPA at 60% target utilization — aggressive scaling |
    | **HPA-80%** | Kubernetes HPA at 80% target utilization — moderate scaling |
    | **No-Forecast** | Proposed method without ML forecast (uses current demand + δ) |
    | **No-Spot** | Proposed method without spot instances (reserved + on-demand only) |
    | **ML+Opt** | Full proposed method: ML forecast + spot + reserved baseline |

    ### Pricing Model (Azure East US)
    | Instance Type | Price/vCPU·hr |
    |---------------|--------------|
    | On-Demand | $0.048 |
    | Reserved (1-yr) | $0.02976 (38% discount) |
    | Spot | $0.0144 (70% discount) |

    ### Metric Definitions
    - **Cost**: Total USD over simulation period (5-min steps)
    - **SLA Violation %**: Steps where demand > effective capacity / total steps × 100
    """)

st.divider()

# ── Paper Reference Table ─────────────────────────────────────────────────────
st.subheader("📄 Paper Reference Results (Real Azure Trace)")

paper_df = pd.DataFrame([
    {
        "Policy": k,
        "Cost (USD)": v["cost"],
        "SLA Violation (%)": v["sla"],
        "Cost Savings vs HPA-80% (%)": round((PAPER_RESULTS["HPA-80%"]["cost"] - v["cost"]) / PAPER_RESULTS["HPA-80%"]["cost"] * 100, 1),
    }
    for k, v in PAPER_RESULTS.items()
])

st.dataframe(
    paper_df.style.highlight_min(
        subset=["Cost (USD)"], color="#1b4332"
    ).highlight_min(
        subset=["SLA Violation (%)"], color="#1b4332"
    ).format({
        "Cost (USD)": "${:,.1f}",
        "SLA Violation (%)": "{:.2f}%",
        "Cost Savings vs HPA-80% (%)": "{:+.1f}%",
    }),
    use_container_width=True,
    hide_index=True,
)

st.divider()

# ── Simulation Results (if available) ─────────────────────────────────────────
sim_ran = st.session_state.get("sim_ran", False)
sim_results = st.session_state.get("sim_results", {})

# ── Side-by-side comparison columns ───────────────────────────────────────────
col_paper, col_sim = st.columns(2)

with col_paper:
    st.subheader("📄 Paper (Real Azure Trace)")
    fig_paper_cost = go.Figure(go.Bar(
        x=POLICY_ORDER,
        y=[PAPER_RESULTS[p]["cost"] for p in POLICY_ORDER],
        marker_color=["#4CAF50" if p == "ML+Opt" else "#5b9bd5" for p in POLICY_ORDER],
        text=[f"${PAPER_RESULTS[p]['cost']:,.1f}" for p in POLICY_ORDER],
        textposition="outside",
        name="Paper Cost",
    ))
    fig_paper_cost.update_layout(
        yaxis_title="Cost (USD)",
        title="Paper: Total Cost by Policy",
        height=320,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
    )
    st.plotly_chart(fig_paper_cost, use_container_width=True)

    fig_paper_sla = go.Figure(go.Bar(
        x=POLICY_ORDER,
        y=[PAPER_RESULTS[p]["sla"] for p in POLICY_ORDER],
        marker_color=["#4CAF50" if p == "ML+Opt" else "#e74c3c" for p in POLICY_ORDER],
        text=[f"{PAPER_RESULTS[p]['sla']:.2f}%" for p in POLICY_ORDER],
        textposition="outside",
        name="Paper SLA",
    ))
    fig_paper_sla.update_layout(
        yaxis_title="SLA Violation (%)",
        title="Paper: SLA Violation by Policy",
        height=320,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
    )
    st.plotly_chart(fig_paper_sla, use_container_width=True)

with col_sim:
    st.subheader("🖥️ Your Simulation Results")
    if not sim_ran or not sim_results:
        st.info("Run simulation to see your results here.")
    else:
        sim_policy_names = list(sim_results.keys())
        sim_costs = [sim_results[p]["metrics"].get("total_cost", 0) for p in sim_policy_names]
        sim_slas = [sim_results[p]["metrics"].get("sla_viol_pct", 0) for p in sim_policy_names]

        proposed_key = next(
            (k for k in sim_results if "ML" in k or "Opt" in k or "Proposed" in k),
            sim_policy_names[-1]
        )

        fig_sim_cost = go.Figure(go.Bar(
            x=sim_policy_names,
            y=sim_costs,
            marker_color=["#4CAF50" if p == proposed_key else "#5b9bd5" for p in sim_policy_names],
            text=[f"${c:,.1f}" for c in sim_costs],
            textposition="outside",
            name="Sim Cost",
        ))
        fig_sim_cost.update_layout(
            yaxis_title="Cost (USD)",
            title="Simulation: Total Cost by Policy",
            height=320,
            margin=dict(l=0, r=0, t=40, b=0),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
        )
        st.plotly_chart(fig_sim_cost, use_container_width=True)

        fig_sim_sla = go.Figure(go.Bar(
            x=sim_policy_names,
            y=sim_slas,
            marker_color=["#4CAF50" if p == proposed_key else "#e74c3c" for p in sim_policy_names],
            text=[f"{v:.2f}%" for v in sim_slas],
            textposition="outside",
            name="Sim SLA",
        ))
        fig_sim_sla.update_layout(
            yaxis_title="SLA Violation (%)",
            title="Simulation: SLA Violation by Policy",
            height=320,
            margin=dict(l=0, r=0, t=40, b=0),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
        )
        st.plotly_chart(fig_sim_sla, use_container_width=True)

st.divider()

# ── Combined Overlay Chart ────────────────────────────────────────────────────
st.subheader("🔄 Paper vs Simulation — Combined Cost Comparison")

fig_combined = go.Figure()

# Paper bars
fig_combined.add_trace(go.Bar(
    name="Paper (Real Azure)",
    x=POLICY_ORDER,
    y=[PAPER_RESULTS[p]["cost"] for p in POLICY_ORDER],
    marker_color="#5b9bd5",
    opacity=0.85,
))

# Simulation bars (if available)
if sim_ran and sim_results:
    # Try to map sim policy names to paper policy order
    sim_costs_ordered = []
    for paper_pol in POLICY_ORDER:
        matched = next(
            (sim_results[k]["metrics"].get("total_cost", None)
             for k in sim_results
             if paper_pol.lower().replace("-", "").replace("%", "").replace(" ", "") in
                k.lower().replace("-", "").replace("%", "").replace("_", "").replace(" ", "")),
            None
        )
        sim_costs_ordered.append(matched)

    fig_combined.add_trace(go.Bar(
        name="Your Simulation",
        x=POLICY_ORDER,
        y=sim_costs_ordered,
        marker_color="#ff8c00",
        opacity=0.85,
    ))

fig_combined.update_layout(
    barmode="group",
    yaxis_title="Cost (USD)",
    xaxis_title="Policy",
    legend=dict(orientation="h"),
    height=380,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e0e0e0"),
)
st.plotly_chart(fig_combined, use_container_width=True)

# ── Key Findings ──────────────────────────────────────────────────────────────
st.subheader("🔑 Key Research Findings")
st.markdown(f"""
From the paper's real Azure trace results:

| Finding | Detail |
|---------|--------|
| **Best Cost** | ML+Opt (${PAPER_RESULTS['ML+Opt']['cost']:,.1f}) — 40% cheaper than HPA-80% |
| **Best SLA** | HPA-60% ({PAPER_RESULTS['HPA-60%']['sla']:.2f}%) — most conservative |
| **ML+Opt SLA** | {PAPER_RESULTS['ML+Opt']['sla']:.2f}% — acceptable trade-off for massive cost savings |
| **No-Forecast** | ${PAPER_RESULTS['No-Forecast']['cost']:,.1f} cost but {PAPER_RESULTS['No-Forecast']['sla']:.2f}% SLA violation — ML forecast is essential |
| **No-Spot** | ${PAPER_RESULTS['No-Spot']['cost']:,.1f} — spot instances save ~{(PAPER_RESULTS["No-Spot"]["cost"]-PAPER_RESULTS["ML+Opt"]["cost"])/PAPER_RESULTS["No-Spot"]["cost"]*100:.1f}% |

> ⚠️ **Note:** Simulation results use a **synthetic** dataset calibrated to match the Azure trace statistics.
> Minor differences from paper values are expected due to stochastic spot interruption modeling.
""")
