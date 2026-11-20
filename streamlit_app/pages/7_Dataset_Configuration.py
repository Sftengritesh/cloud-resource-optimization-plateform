"""
pages/7_Dataset_Configuration.py — Dataset Management, Model Training, Simulation & Exports
AI-Based Cloud Resource Optimization Platform | Chandigarh University • IEEE Format
"""

import os
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.forecasting import WorkloadForecaster
from simulation.resource_allocator import CloudResourceAllocator
from simulation.workload_generator import generate_azure_trace, generate_synthetic
from utils.data_loader import detect_demand_column, load_csv, normalize_demand
from utils.metrics import compute_forecast_metrics, compute_simulation_metrics
from utils.report_generator import generate_pdf_report

st.set_page_config(
    page_title="Dataset & Configuration",
    page_icon="🛠️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom Styling ────────────────────────────────────────────────────────────
st.markdown("""
<style>
.section-hdr {
    font-size: 1.25rem;
    font-weight: 700;
    color: #00B4D8;
    margin-bottom: 0.5rem;
}
.stat-box {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    text-align: center;
}
.stat-val {
    font-size: 1.4rem;
    font-weight: 700;
    color: #E6EDF3;
}
.stat-lbl {
    font-size: 0.8rem;
    color: #8B949E;
}
</style>
""", unsafe_allow_html=True)

st.title("🛠️ Dataset & Configuration")
st.markdown(
    "Configure datasets, set simulation parameters, train the ML workload forecaster, "
    "run comparative multi-tier policy simulations, and export research artifacts."
)

# Initialize session state if missing
if "sim_ran" not in st.session_state:
    st.session_state["sim_ran"] = False
if "forecaster" not in st.session_state:
    st.session_state["forecaster"] = None
if "sim_results" not in st.session_state:
    st.session_state["sim_results"] = {}
if "dataset_info" not in st.session_state:
    st.session_state["dataset_info"] = {}
if "demand_series" not in st.session_state:
    st.session_state["demand_series"] = None
if "forecast_metrics" not in st.session_state:
    st.session_state["forecast_metrics"] = {}

tab_dataset, tab_simulation, tab_exports = st.tabs([
    "📁 1. Dataset Selection & Inspection",
    "⚡ 2. Model Training & Policy Simulation",
    "📥 3. Research Artifacts & Exports"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: DATASET SELECTION & INSPECTION
# ══════════════════════════════════════════════════════════════════════════════
with tab_dataset:
    st.markdown('<div class="section-hdr">Workload Telemetry Selection</div>', unsafe_allow_html=True)

    dataset_choice = st.radio(
        "Choose Telemetry Source:",
        [
            "Azure Functions 2019 Production Trace (14 Days, 4032 Steps @ 5-min)",
            "Synthetic Stress Workload (28 Days, 8064 Steps, 56 Bursts)",
            "Upload Custom Workload CSV"
        ],
        index=0
    )

    c_seed, c_split = st.columns([1, 2])
    with c_seed:
        seed_val = st.number_input("Random Seed for Generation / Noise", min_value=0, max_value=9999, value=42, step=1)

    loaded_df = None
    dataset_name = ""
    train_end = 0
    val_end = 0

    if "Azure Functions" in dataset_choice:
        dataset_name = "Azure Functions 2019 Production Trace"
        loaded_df = generate_azure_trace(random_state=seed_val)
        train_end = 2016  # Days 1-7 (train + val)
        val_end = 2016    # Days 8-14 are pure test
        st.caption(
            "ℹ️ **Azure Functions 2019 Trace**: 14 continuous days at 5-min intervals (4,032 steps). "
            "Days 1–7 used for training (80%) and validation residual calibration (20%). "
            "Days 8–14 represent the evaluation test week."
        )

    elif "Synthetic Stress" in dataset_choice:
        dataset_name = "Synthetic Stress Workload"
        loaded_df = generate_synthetic(seed=seed_val)
        train_end = 4032  # Days 1-14
        val_end = 4032    # Days 15-28 test
        st.caption(
            "ℹ️ **Synthetic Stress Trace**: 28 continuous days (8,064 steps) with diurnal rhythms, "
            "weekend reductions (-35 vCPU), Gaussian noise (σ=8), and 56 unpredictable traffic surges (+40 to +110 vCPU)."
        )

    else:
        dataset_name = "Custom Uploaded Workload"
        uploaded_file = st.file_uploader("Upload CSV File (must have timestamp/demand values)", type=["csv"])
        if uploaded_file is not None:
            try:
                raw_df = load_csv(uploaded_file)
                detected_col = detect_demand_column(raw_df)
                st.success(f"Detected demand column: `{detected_col}`")
                norm_choice = st.checkbox("Normalize workload mean to 120.0 vCPU using training split", value=True)
                raw_df = raw_df.rename(columns={detected_col: "demand_vcpu"})
                n_total = len(raw_df)
                train_end = int(n_total * 0.5)
                val_end = int(n_total * 0.7)
                if norm_choice:
                    raw_df["demand_vcpu"] = normalize_demand(raw_df["demand_vcpu"].values, train_end, target_mean=120.0)
                loaded_df = raw_df
                if "step" not in loaded_df.columns:
                    loaded_df["step"] = np.arange(len(loaded_df))
            except Exception as e:
                st.error(f"Error parsing CSV: {e}")

    # Inspect dataset if loaded
    if loaded_df is not None:
        demand_vals = loaded_df["demand_vcpu"].values
        n_steps = len(demand_vals)

        st.markdown("---")
        st.markdown("### 📊 Dataset Summary Statistics")

        s1, s2, s3, s4, s5 = st.columns(5)
        s1.metric("Total Steps", f"{n_steps:,}")
        s2.metric("Mean Demand", f"{np.mean(demand_vals):.1f} vCPU")
        s3.metric("Peak Demand", f"{np.max(demand_vals):.1f} vCPU")
        s4.metric("Min Demand", f"{np.min(demand_vals):.1f} vCPU")
        s5.metric("Std Deviation", f"{np.std(demand_vals):.2f} vCPU")

        # Interactive chart of the dataset
        st.markdown("### 📈 Workload Demand Profile (Chronological)")
        fig_profile = go.Figure()
        steps = loaded_df["step"] if "step" in loaded_df.columns else np.arange(n_steps)

        # Plot full trace
        fig_profile.add_trace(go.Scatter(
            x=steps,
            y=demand_vals,
            mode="lines",
            name="Demand (vCPU)",
            line=dict(color="#00B4D8", width=1.5)
        ))

        # Add vertical line for train/test split
        if train_end < n_steps:
            fig_profile.add_vline(
                x=train_end,
                line_dash="dash",
                line_color="#F0883E",
                annotation_text="Train / Test Split",
                annotation_position="top left"
            )

        fig_profile.update_layout(
            height=340,
            margin=dict(l=0, r=0, t=30, b=0),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis_title="vCPU Demand",
            xaxis_title="5-minute Step",
            font=dict(color="#E6EDF3")
        )
        st.plotly_chart(fig_profile, use_container_width=True)

        with st.expander("🔍 View Raw Telemetry Records (First 15 Rows)"):
            st.dataframe(loaded_df.head(15), use_container_width=True)

        # Store in session state staging
        if st.button("💾 Apply & Load This Dataset for Simulation", type="primary", use_container_width=True):
            st.session_state["staged_df"] = loaded_df
            st.session_state["staged_name"] = dataset_name
            st.session_state["staged_train_end"] = train_end
            st.session_state["staged_val_end"] = val_end
            st.success(f"✓ `{dataset_name}` loaded into session state! Proceed to Tab 2 to train and simulate.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: MODEL TRAINING & POLICY SIMULATION
# ══════════════════════════════════════════════════════════════════════════════
with tab_simulation:
    st.markdown('<div class="section-hdr">Model Training & Simulation Execution</div>', unsafe_allow_html=True)

    # Use staged dataset or generate default if not staged
    active_df = st.session_state.get("staged_df")
    active_name = st.session_state.get("staged_name", "Azure Functions 2019 Production Trace")
    active_train_end = st.session_state.get("staged_train_end", 2016)
    active_val_end = st.session_state.get("staged_val_end", 2016)

    if active_df is None:
        active_df = generate_azure_trace(random_state=42)
        active_train_end = 2016
        active_val_end = 2016
        st.session_state["staged_df"] = active_df
        st.session_state["staged_name"] = active_name
        st.session_state["staged_train_end"] = active_train_end
        st.session_state["staged_val_end"] = active_val_end

    st.info(f"📁 Active Dataset: **{active_name}** ({len(active_df):,} steps).", icon="ℹ️")

    # Hyperparameters
    p1, p2, p3 = st.columns(3)
    with p1:
        look_ahead_L = st.slider(
            "Look-ahead Horizon L (steps)",
            min_value=1,
            max_value=6,
            value=2,
            help="L=2 corresponds to 10 minutes (two 5-min intervals), matching VM actuator provisioning delay."
        )
    with p2:
        safety_q = st.select_slider(
            "Safety Margin Quantile q",
            options=[0.95, 0.97, 0.99, 0.995, 0.999, 1.0],
            value=0.999,
            help="Validation residual quantile used to compute the SLA safety headroom delta."
        )
    with p3:
        spot_seed = st.number_input("Spot Interruption Seed", min_value=0, max_value=9999, value=42, step=1)

    st.markdown("""
    **Research Cost Model Parameters:**
    - On-Demand Price: **$0.048 / vCPU-h**
    - Reserved Price: **$0.02976 / vCPU-h** (38% discount)
    - Spot Price: **$0.01440 / vCPU-h** (70% discount)
    - Spot Preemption Risk: **ρ = 0.004 / unit / step** (Binomial disruption)
    - Spot Allocation Cap: **40% of excess**
    """)

    st.markdown("---")

    col_btn1, col_btn2 = st.columns(2)

    with col_btn1:
        train_btn = st.button("🤖 Step 1: Train ML Forecaster", type="secondary", use_container_width=True)

    with col_btn2:
        sim_btn = st.button("🚀 Step 2: Run All 6 Policy Simulations", type="primary", use_container_width=True)

    # ── Execute Step 1: Training ──
    if train_btn:
        with st.spinner("Extracting 17 features and fitting HistGradientBoostingRegressor (200 estimators)..."):
            demand_series = active_df["demand_vcpu"].values
            n = len(demand_series)
            tr_end = min(active_train_end, int(n * 0.7))
            v_end = min(active_val_end if active_val_end > tr_end else int(tr_end * 1.2), int(n * 0.8))

            forecaster = WorkloadForecaster()
            fit_metrics = forecaster.fit(demand_series, tr_end, v_end, q=safety_q)

            st.session_state["forecaster"] = forecaster
            st.session_state["demand_series"] = demand_series
            st.session_state["forecast_metrics"] = fit_metrics
            st.session_state["dataset_info"] = {
                "name": active_name,
                "n_steps": n,
                "train_end": tr_end,
                "val_end": v_end,
                "split_summary": f"{tr_end} train / {n - tr_end} test",
                "reserved_r": fit_metrics.get("reserved_r", 87.2),
                "safety_delta": fit_metrics.get("safety_delta", 18.2),
                "train_peak": float(np.max(demand_series[:tr_end])),
                "safety_q": safety_q,
                "L": look_ahead_L,
            }
            st.success("✓ ML Forecaster successfully trained and persisted!")
            st.rerun()

    # ── Execute Step 2: Simulation ──
    if sim_btn:
        with st.spinner("Executing trace-driven simulator for all 6 policies with spot interruptions..."):
            demand_series = active_df["demand_vcpu"].values
            n = len(demand_series)
            tr_end = min(active_train_end, int(n * 0.7))

            # Ensure forecaster is trained
            forecaster = st.session_state.get("forecaster")
            if forecaster is None or not forecaster.is_fitted:
                v_end = min(active_val_end if active_val_end > tr_end else int(tr_end * 1.2), int(n * 0.8))
                forecaster = WorkloadForecaster()
                fit_metrics = forecaster.fit(demand_series, tr_end, v_end, q=safety_q)
                st.session_state["forecaster"] = forecaster
                st.session_state["forecast_metrics"] = fit_metrics

            res_r = st.session_state.get("dataset_info", {}).get("reserved_r", float(np.percentile(demand_series[:tr_end], 25)))
            s_delta = st.session_state.get("dataset_info", {}).get("safety_delta", 18.2)
            tr_peak = float(np.max(demand_series[:tr_end]))

            allocator = CloudResourceAllocator(forecaster=forecaster)
            # Evaluate on the test partition
            eval_series = demand_series[tr_end:] if tr_end < n else demand_series

            sim_results = allocator.run_all_policies(
                demand_series=eval_series,
                reserved_r=res_r,
                safety_delta=s_delta,
                train_peak=tr_peak,
                forecaster=forecaster,
                L=look_ahead_L,
                seed=spot_seed,
            )

            st.session_state["sim_results"] = sim_results
            st.session_state["sim_ran"] = True
            st.session_state["demand_series"] = demand_series
            st.session_state["dataset_info"].update({
                "name": active_name,
                "n_steps": n,
                "eval_steps": len(eval_series),
                "train_end": tr_end,
                "reserved_r": res_r,
                "safety_delta": s_delta,
                "train_peak": tr_peak,
            })
            st.success("✓ Simulation complete across all 6 policies!")
            st.rerun()

    # ── Display live results if available ──
    if st.session_state.get("sim_ran") and st.session_state.get("sim_results"):
        st.markdown("---")
        st.subheader("📋 Immediate Comparative Results Summary")

        sr = st.session_state["sim_results"]
        summary_rows = []
        static_cost = sr.get("Static-Peak", {}).get("metrics", {}).get("total_cost", 1.0)

        for p_name, data in sr.items():
            m = data["metrics"]
            cost = m.get("total_cost", 0.0)
            savings = ((static_cost - cost) / static_cost * 100) if static_cost > 0 else 0.0
            summary_rows.append({
                "Policy": p_name,
                "Total Cost (USD)": f"${cost:,.2f}",
                "SLA Violation Rate": f"{m.get('sla_viol_pct', 0):.2f}%",
                "Avg Utilization": f"{m.get('avg_utilization', 0):.1f}%",
                "Scaling Actions": m.get("scaling_actions", 0),
                "Spot Disruptions": m.get("spot_interruptions", 0),
                "Savings vs Static-Peak": f"{savings:+.1f}%",
            })

        st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)
        st.info("💡 You can now view detailed visualizations in **1_Dashboard**, **3_Resource_Allocation**, **4_Cost_Optimization**, and **6_Research_Comparison**.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: RESEARCH ARTIFACTS & EXPORTS
# ══════════════════════════════════════════════════════════════════════════════
with tab_exports:
    st.markdown('<div class="section-hdr">Export Data & Research Report</div>', unsafe_allow_html=True)
    st.markdown("Download experimental results as CSV files or generate the comprehensive IEEE-format PDF research report.")

    if not st.session_state.get("sim_ran"):
        st.warning("⚠️ Please train the model and run simulations first in Tab 2 to unlock exports.")
    else:
        sr = st.session_state["sim_results"]
        ds_info = st.session_state.get("dataset_info", {})
        fm = st.session_state.get("forecast_metrics", {})

        c_pdf, c_csv1 = st.columns([1, 1])

        with c_pdf:
            st.markdown("### 📄 Official Research PDF Report")
            st.markdown(
                "Generates a complete multi-page IEEE-format experiment report with executive summary, "
                "dataset characteristics, ML metrics, policy comparisons, and conclusions."
            )
            try:
                pdf_bytes = generate_pdf_report(ds_info, fm, sr)
                st.download_button(
                    label="📥 Download Research Experiment Report (PDF)",
                    data=pdf_bytes,
                    file_name=f"Cloud_Optimization_Report_{ds_info.get('name', 'experiment').replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error generating PDF: {e}")

        with c_csv1:
            st.markdown("### 📊 Policy Metrics Comparison Table")
            summary_df = pd.DataFrame([
                {
                    "policy": p_name,
                    "total_cost_usd": data["metrics"].get("total_cost", 0),
                    "sla_viol_pct": data["metrics"].get("sla_viol_pct", 0),
                    "avg_utilization_pct": data["metrics"].get("avg_utilization", 0),
                    "scaling_actions": data["metrics"].get("scaling_actions", 0),
                    "spot_interruptions": data["metrics"].get("spot_interruptions", 0),
                    "unmet_demand_vcpu": data["metrics"].get("unmet_demand_vcpu", 0),
                }
                for p_name, data in sr.items()
            ])
            csv_summary = summary_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Policy Comparison (CSV)",
                data=csv_summary,
                file_name="policy_comparison_metrics.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.markdown("---")
        st.markdown("### 📈 Step-by-Step Simulation Traces")

        c_csv2, c_csv3 = st.columns(2)

        with c_csv2:
            # Proposed method trace
            proposed_key = next((k for k in sr if "ML" in k or "Opt" in k or "Proposed" in k), list(sr.keys())[-1])
            prop_df = sr[proposed_key]["df"]
            prop_csv = prop_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label=f"📥 Download {proposed_key} Step Trace (CSV)",
                data=prop_csv,
                file_name="proposed_method_simulation_trace.csv",
                mime="text/csv",
                use_container_width=True
            )

        with c_csv3:
            # Raw workload series
            if st.session_state.get("staged_df") is not None:
                workload_csv = st.session_state["staged_df"].to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Download Raw Workload Telemetry (CSV)",
                    data=workload_csv,
                    file_name="workload_telemetry.csv",
                    mime="text/csv",
                    use_container_width=True
                )
