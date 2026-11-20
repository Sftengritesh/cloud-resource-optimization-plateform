"""
app.py — Entry point for the AI-Based Cloud Resource Optimization Streamlit App
Chandigarh University | IEEE Research Platform
"""

import streamlit as st

st.set_page_config(
    page_title="AI Cloud Resource Optimizer",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Hero section */
.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #00B4D8, #0096C7, #48CAE4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.4rem;
}
.hero-subtitle {
    font-size: 1.15rem;
    color: #8B949E;
    margin-bottom: 2rem;
}

/* Feature cards */
.feature-card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 1.5rem 1.2rem;
    text-align: center;
    height: 100%;
    transition: border-color 0.2s;
}
.feature-card:hover {
    border-color: #00B4D8;
}
.feature-icon {
    font-size: 2.5rem;
    margin-bottom: 0.6rem;
}
.feature-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #E6EDF3;
    margin-bottom: 0.4rem;
}
.feature-desc {
    font-size: 0.88rem;
    color: #8B949E;
    line-height: 1.5;
}

/* Status pills */
.status-ok {
    display: inline-block;
    background: #1F4A2E;
    color: #3FB950;
    border: 1px solid #3FB950;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.78rem;
    font-weight: 600;
}
.status-warn {
    display: inline-block;
    background: #3D2A1E;
    color: #F0883E;
    border: 1px solid #F0883E;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.78rem;
    font-weight: 600;
}

/* Quick start box */
.quickstart-box {
    background: #161B22;
    border: 1px solid #30363D;
    border-left: 4px solid #00B4D8;
    border-radius: 8px;
    padding: 1rem 1.4rem;
}

/* System status panel */
.sys-panel {
    background: #0D1117;
    border: 1px solid #21262D;
    border-radius: 10px;
    padding: 1rem 1.4rem;
}
.sys-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.4rem 0;
    border-bottom: 1px solid #21262D;
    font-size: 0.88rem;
}
.sys-row:last-child { border-bottom: none; }
.sys-label { color: #8B949E; }
.sys-value { color: #E6EDF3; font-weight: 600; }

/* Sidebar branding */
.sidebar-brand {
    font-size: 1.6rem;
    font-weight: 800;
    color: #00B4D8;
}
.sidebar-sub {
    font-size: 0.82rem;
    color: #8B949E;
    margin-top: -4px;
}
.sidebar-attr {
    font-size: 0.75rem;
    color: #484F58;
    margin-top: 0.5rem;
}
</style>
""", unsafe_allow_html=True)

# ── Session state initialisation ────────────────────────────────────────────
_DEFAULTS = {
    "sim_ran": False,
    "forecaster": None,
    "sim_results": {},
    "dataset_info": {},
    "demand_series": None,
    "forecast_metrics": {},
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-brand">☁️ OptiCloud AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">AI-Based Cloud Resource Optimization</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-attr">Chandigarh University • IEEE Format</div>', unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("**📂 Navigation**")
    st.info(
        "Use the **pages** list above to navigate between modules:\n\n"
        "1. 📊 Dashboard\n"
        "2. 🔮 Forecasting\n"
        "3. ⚙️ Simulation\n"
        "4. 💰 Cost Analysis\n"
        "5. 📈 SLA Monitor\n"
        "6. 🔬 Research Comparison\n"
        "7. 🛠️ Dataset & Config",
        icon="💡"
    )

    st.markdown("---")

    st.markdown("**🔧 System Status**")

    model_trained = st.session_state["forecaster"] is not None
    sim_done = st.session_state["sim_ran"]

    col_a, col_b = st.columns([2, 3])
    with col_a:
        st.markdown("Model")
    with col_b:
        if model_trained:
            st.markdown('<span class="status-ok">✓ Trained</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-warn">⚠ Not trained</span>', unsafe_allow_html=True)

    col_c, col_d = st.columns([2, 3])
    with col_c:
        st.markdown("Simulation")
    with col_d:
        if sim_done:
            st.markdown('<span class="status-ok">✓ Complete</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-warn">⚠ Pending</span>', unsafe_allow_html=True)

    if not model_trained or not sim_done:
        st.caption("👉 Go to **Dataset & Config** (page 7) to get started.")

    st.markdown("---")
    st.markdown('<div class="sidebar-attr">v1.0.0 • Research Edition</div>', unsafe_allow_html=True)

# ── Landing page ─────────────────────────────────────────────────────────────
# Hero
st.markdown(
    '<div class="hero-title">AI-Based Cloud Resource Optimization Platform</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="hero-subtitle">'
    'An end-to-end research platform combining ML workload forecasting, '
    'three-tier resource allocation, and cost/SLA trade-off analysis — '
    'benchmarked on real Azure Functions traces.'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown("---")

# Feature cards
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("""
<div class="feature-card">
  <div class="feature-icon">🤖</div>
  <div class="feature-title">ML Workload Forecasting</div>
  <div class="feature-desc">
    HistGradientBoosting regressor with 17 engineered features — 12 demand lags,
    diurnal Fourier terms, and day-of-week indicator. Predicts future vCPU demand
    L steps ahead with quantile-based safety margins.
  </div>
</div>
""", unsafe_allow_html=True)

with c2:
    st.markdown("""
<div class="feature-card">
  <div class="feature-icon">💰</div>
  <div class="feature-title">Cost Optimization</div>
  <div class="feature-desc">
    Three-tier allocation (Reserved → Spot → On-Demand) minimises spend.
    Benchmarked against Static-Peak, HPA-60%, HPA-80%, No-Forecast, and
    No-Spot baselines. Achieves up to 40% cost reduction.
  </div>
</div>
""", unsafe_allow_html=True)

with c3:
    st.markdown("""
<div class="feature-card">
  <div class="feature-icon">📋</div>
  <div class="feature-title">SLA Management</div>
  <div class="feature-desc">
    Real-time SLA violation tracking with Spot interruption modelling
    (ρ = 0.4%). Maintains SLA compliance while aggressively exploiting
    cheaper instance types — target &lt; 0.6% violation rate.
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Quick start
st.markdown("### 🚀 Quick Start")
st.markdown("""
<div class="quickstart-box">
<ol style="margin:0; padding-left:1.3rem; color:#C9D1D9; font-size:0.92rem; line-height:2;">
  <li>Go to <strong>Dataset &amp; Config</strong> (page 7 in the sidebar)</li>
  <li>Choose <em>Azure Functions 2019 (Synthetic)</em> or upload a CSV</li>
  <li>Click <strong>Generate &amp; Train</strong> — the ML model trains in seconds</li>
  <li>Click <strong>Run All Policy Simulations</strong> to compare all 6 policies</li>
  <li>Explore results across the <strong>Dashboard, Forecasting, Cost Analysis,</strong> and <strong>SLA Monitor</strong> pages</li>
  <li>Download the auto-generated <strong>IEEE-format PDF report</strong> from the Report page</li>
</ol>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# System status panel
st.markdown("### 🖥️ System Status")

ds_info = st.session_state.get("dataset_info", {})
fm = st.session_state.get("forecast_metrics", {})
sr = st.session_state.get("sim_results", {})

col_left, col_right = st.columns(2)

with col_left:
    st.markdown("**Dataset & Model**")
    rows_l = {
        "Dataset": ds_info.get("name", "—"),
        "Steps loaded": str(ds_info.get("n_steps", "—")),
        "Train / Val / Test": ds_info.get("split_summary", "—"),
        "Model": "HistGradientBoosting" if model_trained else "Not trained",
        "MAE": f"{fm.get('mae', 0):.3f} vCPU" if fm else "—",
        "RMSE": f"{fm.get('rmse', 0):.3f} vCPU" if fm else "—",
        "MAPE": f"{fm.get('mape', 0):.2f}%" if fm else "—",
    }
    for label, value in rows_l.items():
        c_lbl, c_val = st.columns([1, 1])
        c_lbl.caption(label)
        c_val.markdown(f"**{value}**")

with col_right:
    st.markdown("**Simulation**")
    if sim_done and sr:
        proposed = sr.get("ML+Opt (Proposed)", {})
        p_metrics = proposed.get("metrics", {})
        rows_r = {
            "Policies compared": str(len(sr)),
            "Best cost policy": min(sr, key=lambda k: sr[k].get("metrics", {}).get("total_cost", float("inf"))),
            "Proposed cost ($)": f"{p_metrics.get('total_cost', 0):.2f}" if p_metrics else "—",
            "Proposed SLA viol.": f"{p_metrics.get('sla_viol_pct', 0):.2f}%" if p_metrics else "—",
            "Spot interruptions": str(int(p_metrics.get("spot_interruptions", 0))) if p_metrics else "—",
        }
    else:
        rows_r = {
            "Status": "Run simulation first",
            "Policies": "6 (Static-Peak, HPA×2, No-Forecast, No-Spot, ML+Opt)",
        }
    for label, value in rows_r.items():
        c_lbl, c_val = st.columns([1, 1])
        c_lbl.caption(label)
        c_val.markdown(f"**{value}**")

st.markdown("---")
st.caption(
    "📄 Research: *AI-Based Cloud Resource Optimization* | "
    "Chandigarh University | IEEE Format | 2024"
)
