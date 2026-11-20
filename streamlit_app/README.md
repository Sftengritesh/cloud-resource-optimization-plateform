# ☁️ OptiCloud AI — AI-Based Cloud Resource Optimization Platform

> **Research Platform** | Chandigarh University | IEEE Format | 2024

A fully interactive Streamlit research application that benchmarks an ML-driven,
three-tier cloud resource allocation strategy against five industry-standard baselines,
using real and synthetic Azure Functions workload traces.

---

## 📄 Research Paper Reference

**Title:** AI-Based Cloud Resource Optimization Using Machine Learning Workload Forecasting  
**Institution:** Chandigarh University  
**Format:** IEEE  
**Year:** 2024  

**Key Claim:** The proposed ML+Opt policy reduces cloud spend by ~51% vs Static-Peak provisioning while keeping SLA violations below 0.6%.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| UI / App | Streamlit ≥ 1.28 |
| ML Model | scikit-learn `HistGradientBoostingRegressor` |
| Data | pandas, NumPy |
| Visualisation | Plotly Express / Graph Objects |
| PDF Report | fpdf2 |
| Persistence | joblib |
| Language | Python 3.10+ |

---

## ⚙️ Installation

```bash
# 1. Clone / download the project
cd streamlit_app

# 2. (Recommended) Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows PowerShell

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Running the App

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501** by default.

> **Tip:** Use the **Dataset & Config** page (page 7) first to train the model and run simulations before exploring other pages.

---

## 📂 Project Structure

```
streamlit_app/
├── app.py                        # Landing page & session-state init
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── config.toml               # Dark theme & server settings
│
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Workload_Prediction.py
│   ├── 3_Resource_Allocation.py
│   ├── 4_Cost_Optimization.py
│   ├── 5_SLA_Performance.py
│   ├── 6_Research_Comparison.py
│   └── 7_Dataset_Configuration.py
│
├── models/
│   ├── __init__.py
│   ├── forecasting.py            # WorkloadForecaster class
│   └── saved/                    # Persisted joblib model & metrics.json
│
├── simulation/
│   ├── __init__.py
│   ├── workload_generator.py     # Azure trace & synthetic generators
│   └── resource_allocator.py    # CloudResourceAllocator (6 policies)
│
└── utils/
    ├── __init__.py
    ├── metrics.py                # Forecast & simulation metric helpers
    ├── data_loader.py            # CSV ingestion & normalisation
    └── report_generator.py      # fpdf2 IEEE PDF report builder
```

---

## 📊 Dataset Options

### 1. Azure Functions 2019 (Synthetic Replica)
- **4 032 steps** (14 days × 288 five-minute intervals per day)
- **Days 1–7:** Training + Validation (80/20 chronological split)
- **Days 8–14:** Test set
- Base demand ≈ 120 vCPU | Diurnal sine wave | AR(1) noise σ = 1.25 | Weekend dip −13 vCPU

### 2. Extended Synthetic
- **8 064 steps** (28 days)
- **Days 1–14:** Training | **Days 15–28:** Test
- Base ≈ 120 vCPU | Diurnal ±30 vCPU | Gaussian noise σ = 8 | Weekend dip −35 vCPU | 56 random burst events

### 3. Upload Your Own CSV
- Must contain a numeric demand column (detected automatically)
- Resampled to 5-minute steps if a timestamp column is present

---

## 🤖 Algorithm Explanation — Three-Tier Allocation

The proposed policy allocates capacity from three instance tiers every 5-minute step:

### Notation
| Symbol | Meaning |
|---|---|
| `D(t)` | Target capacity at step *t* |
| `R` | Reserved baseline (constant) |
| `E(t)` | Excess demand above reserved |
| `S(t)` | Spot allocation |
| `O(t)` | On-Demand allocation |
| `I(t)` | Spot interruptions (random) |
| `Cap(t)` | Effective capacity |

### Formulas

```
# 1. Forecast-based target
D(t) = ceil( forecast(t + L) + safety_delta )

# 2. Reserved tier (cheapest, always running)
R = percentile(train_demand, 25)

# 3. Excess above reserved
E(t) = max( D(t) − R, 0 )

# 4. Spot tier (up to 40% of excess or target)
S(t) = min( floor(0.4 · E(t)),  floor(0.4 · D(t)) )   if use_spot else 0

# 5. On-Demand tier (remainder)
O(t) = max( E(t) − S(t), 0 )

# 6. Spot interruptions (Binomial, ρ = 0.4% per step)
I(t) ~ Binomial( S(t), 0.004 )

# 7. Effective capacity
Cap(t) = R + O(t) + S(t) − I(t)

# 8. SLA violation
violation(t) = demand(t) > Cap(t)

# 9. Step cost
cost(t) = ( R·$0.02976 + O(t)·$0.0480 + S(t)·$0.0144 ) × (5/60) hours
```

### Safety Delta (Quantile Margin)
```
safety_delta = quantile( |val_residuals|, 0.999 )
```
Computed on validation residuals to ensure robust coverage of demand spikes.

---

## 📈 Expected Outputs

After running simulations you will see:

| Output | Location |
|---|---|
| Demand forecast plot with confidence band | Forecasting page |
| Policy cost bar chart (6 policies) | Dashboard / Cost Analysis |
| SLA violation timeline | SLA Monitor |
| Spot vs On-Demand breakdown | Cost Analysis |
| Side-by-side vs paper reference values | Research Comparison |
| Downloadable IEEE-format PDF report | Report / Dashboard |
| Downloadable per-step CSV per policy | Dataset & Config |

### Typical Results (Azure Trace, Reference Paper)

| Policy | Cost (USD) | SLA Viol. % |
|---|---|---|
| Static-Peak | $1 441.40 | 0.20% |
| HPA-60% | $1 564.00 | 0.05% |
| HPA-80% | $1 173.80 | 0.10% |
| No-Forecast | $699.40 | 1.71% |
| No-Spot | $759.10 | 0.50% |
| **ML+Opt (Proposed)** | **$701.80** | **0.51%** |

> The proposed policy matches No-Forecast cost while reducing SLA violations by **3.4×**.

---

## 📜 License

For academic / research use only. Attribution required.  
© 2024 Chandigarh University — AI & Cloud Computing Research Group.
