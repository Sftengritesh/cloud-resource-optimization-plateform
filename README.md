# AI-Based Cloud Resource Optimization Platform

> **University Viva & Final Research Presentation Ready**  
> **Affiliation:** Chandigarh University • IEEE Research Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67-FF4B4B.svg)](https://streamlit.io/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-HistGradientBoosting-orange.svg)](https://scikit-learn.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive-blue.svg)](https://plotly.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## ⚡ Quickstart: Launching the Research Streamlit Platform

To launch the research application for viva demonstration:

```bash
cd streamlit_app
streamlit run app.py
```
*(Or simply double-click `run_streamlit.bat` in the project root!)*

The platform will open automatically at **[http://localhost:8501](http://localhost:8501)**.

---

An intelligent cloud resource allocation system that minimizes operational cloud infrastructure costs using **Machine Learning Workload Forecasting (Random Forest)** and **Mixed Integer Linear Programming (PuLP MILP Solver)**.

---

## 📑 Table of Contents
1. [Overview](#-overview)
2. [Key Features](#-key-features)
3. [System Architecture](#-system-architecture)
4. [Technology Stack](#-technology-stack)
5. [ML & Optimization Methodology](#-ml--optimization-methodology)
6. [Project Structure](#-project-structure)
7. [Quickstart: Running Locally](#-quickstart-running-locally)
8. [Running with Docker](#-running-with-docker)
9. [Running with Kubernetes](#-running-with-kubernetes)
10. [REST API Documentation](#-rest-api-documentation)
11. [2-Minute Teacher Demonstration Flow](#-2-minute-teacher-demonstration-flow)
12. [10 Likely Viva Questions & Answers](#-10-likely-viva-questions--answers)
13. [Research Integrity & Limitations](#-research-integrity--limitations)

---

## 🚀 Overview

Traditional enterprise cloud deployments routinely over-provision compute instances by 40%–70% to handle unpredictable peak traffic surges. This leads to massive financial waste as clusters operate at low average utilization (often under 25% CPU).

This platform replaces static over-provisioning with an intelligent two-stage pipeline:
1. **ML Workload Predictor:** A trained Random Forest Regressor models non-linear relationships between incoming traffic telemetries (requests, users, network) and actual computational demand (vCPU cores and RAM).
2. **PuLP MILP Optimizer:** Formulates an exact Mixed Integer Linear Programming model that finds the mathematically lowest-cost combination of cloud instance types that satisfies the predicted demand plus an adjustable **15%–20% safety headroom buffer**.

---

## ✨ Key Features

- **End-to-End Pipeline:** Real dataset generation $\rightarrow$ ML inference $\rightarrow$ Integer programming optimization $\rightarrow$ Visual before/after analytics.
- **Before vs After Visual Comparison:** Clear side-by-side comparison of instances, monthly spend, CPU/memory efficiency, and cost savings.
- **Interactive Scenarios:** One-click demo triggers for **High-Traffic Surge**, **Off-Peak Night Low**, and **Normal Operating Baseline**.
- **Real ML Evaluation Metrics:** Real-time calculation and visualization of $R^2$ score ($98.5\%$), MAE ($0.15$), RMSE ($0.25$), and test-set actual vs predicted curves.
- **Explainable AI Recommendations:** Actionable DevOps recommendations categorized by severity (High, Medium, Low) and financial impact.
- **Simulated AWS Cloud Model:** Zero AWS credentials or billing required to demonstrate the complete platform.
- **Production-Ready Artifacts:** Includes Dockerfiles, `docker-compose.yml`, and Kubernetes deployment manifests.

---

## 🏗 System Architecture

```
Historical Telemetry (CSV)
         │
         ▼
Data Preprocessing & Validation
         │
         ▼
ML Workload Prediction (RandomForestRegressor)
         │  (Forecasts required vCPU cores & GB RAM)
         ▼
Safety Buffer Application (+15% Headroom)
         │
         ▼
PuLP MILP Optimization Solver (Coin-OR CBC)
         │  (Minimizes sum(cost_i * x_i) subject to CPU & RAM constraints)
         ▼
Right-Sized Fleet Allocation & Cost Calculator
         │
         ▼
Interactive React + Vite Analytics Dashboard
```

---

## 🛠 Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS, Recharts, Lucide React, Axios
- **Backend:** Python 3.11, FastAPI, Uvicorn, Pydantic
- **Machine Learning:** pandas, numpy, scikit-learn (RandomForestRegressor), joblib
- **Optimization:** PuLP (Mixed Integer Linear Programming / CBC Solver)
- **Containerization & Orchestration:** Docker, Docker Compose, Kubernetes

---

## 🔬 ML & Optimization Methodology

### Machine Learning Formulation
- **Algorithm:** Multi-target `RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42)`
- **Input Features:** `cpu_utilization`, `memory_utilization`, `network_usage`, `request_count`, `active_users`
- **Target Outputs:** `workload` (index 0–1), `required_cpu` (cores), `required_memory` (GB)
- **Metrics on 200 holdout test samples:** $R^2 \approx 0.985$, $\text{MAE} \approx 0.154$, $\text{RMSE} \approx 0.256$.

### Optimization Formulation (MILP)
$$\text{Minimize } Z = \sum_{i \in \text{Catalog}} c_i \cdot x_i$$
Subject to:
$$\sum_{i} \text{vCPU}_i \cdot x_i \ge \text{Predicted\_CPU} \times (1 + \alpha)$$
$$\sum_{i} \text{RAM}_i \cdot x_i \ge \text{Predicted\_RAM} \times (1 + \alpha)$$
$$\sum_{i} x_i \ge 1, \quad x_i \in \mathbb{Z}_{\ge 0}$$
where $\alpha = 0.15$ (15% safety buffer).

---

## 📁 Project Structure

```
ai-cloud-resource-optimizer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entrypoint & lifecycle
│   │   ├── api/
│   │   │   └── routes.py        # REST API endpoints & Pydantic models
│   │   ├── ml/
│   │   │   ├── dataset.py       # Synthetic cloud workload generator
│   │   │   └── model.py         # RandomForest model training & inference
│   │   ├── optimization/
│   │   │   ├── catalog.py       # Simulated cloud instance catalog & pricing
│   │   │   └── optimizer.py     # PuLP MILP optimization solver
│   │   ├── services/
│   │   │   ├── analytics_service.py      # Telemetry analytics & stats
│   │   │   └── recommendation_service.py # AI recommendations generator
│   │   └── utils/
│   │       └── helpers.py       # Formatting helpers
│   ├── data/
│   │   └── cloud_usage.csv      # 1,000 synthetic hourly records
│   ├── requirements.txt         # Backend Python dependencies
│   └── Dockerfile               # Backend container configuration
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx       # Header with scenario triggers
│   │   │   ├── Sidebar.jsx      # Navigation sidebar
│   │   │   ├── MetricCard.jsx   # Reusable KPI card
│   │   │   ├── BeforeAfterComparison.jsx # Visual comparison centerpiece
│   │   │   ├── OptimizationChart.jsx     # Recharts area/line/bar charts
│   │   │   └── Toast.jsx        # Notification feedback toast
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx            # Main dashboard overview
│   │   │   ├── WorkloadPrediction.jsx   # Interactive ML inference page
│   │   │   ├── ResourceOptimizer.jsx    # Custom scenario MILP solver
│   │   │   ├── UsageAnalytics.jsx       # Searchable telemetry table
│   │   │   ├── Recommendations.jsx      # Prioritized AI recommendations
│   │   │   └── Research.jsx             # Methodology & AWS architecture
│   │   ├── services/
│   │   │   └── api.js           # Axios REST API client
│   │   ├── App.jsx              # Application router & root layout
│   │   ├── main.jsx             # React entrypoint
│   │   └── index.css            # Tailwind directives
│   ├── package.json             # Frontend npm dependencies
│   ├── vite.config.js           # Vite dev proxy configuration
│   ├── tailwind.config.js       # Tailwind theme configuration
│   └── Dockerfile               # Frontend multi-stage Nginx container
├── ml/
│   ├── train_model.py           # Standalone model training script
│   └── saved_models/            # Serialized model & metrics JSON
├── kubernetes/
│   ├── backend-deployment.yaml  # K8s backend Deployment
│   ├── frontend-deployment.yaml # K8s frontend Deployment
│   └── services.yaml            # K8s ClusterIP & LoadBalancer Services
├── docker-compose.yml           # Multi-container orchestration
├── README.md                    # Project documentation
├── PROJECT_REPORT.md            # University academic report
├── ARCHITECTURE.md              # Technical system design
└── .gitignore                   # Git ignore patterns
```

---

## ⚡ Quickstart: Running Locally

### Step 1: Start Backend (Terminal 1)
```bash
# Navigate to backend directory or project root
cd d:\Ritesh\project\Sujeet_research

# Start FastAPI server on port 8000
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
*The backend automatically loads or generates the dataset and trains the ML model on startup.*  
*FastAPI Swagger documentation is accessible at `http://localhost:8000/docs`.*

### Step 2: Start Frontend (Terminal 2)
```bash
# Navigate to frontend directory
cd d:\Ritesh\project\Sujeet_research\frontend

# Start Vite development server
npm run dev
```
*Open your browser and navigate to `http://localhost:5173`.*

---

## 🐳 Running with Docker

Start both frontend and backend with a single command:
```bash
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

To stop:
```bash
docker compose down
```

---

## ☸️ Running with Kubernetes

Deploy manifests to your local or cloud Kubernetes cluster (Minikube / Kind / EKS):
```bash
kubectl apply -f kubernetes/backend-deployment.yaml
kubectl apply -f kubernetes/frontend-deployment.yaml
kubectl apply -f kubernetes/services.yaml
```

To verify pods:
```bash
kubectl get pods -l app=cloud-optimizer
kubectl get services
```

---

## 🌐 REST API Documentation

FastAPI interactive Swagger UI is available at `/docs`.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | API status and health check |
| `GET` | `/api/dashboard` | Aggregated dashboard state & default optimization |
| `GET` | `/api/usage` | Paginated, searchable historical telemetries |
| `GET` | `/api/ml/metrics` | Random Forest metrics ($R^2$, MAE, RMSE, test samples) |
| `POST` | `/api/ml/predict` | Predicts compute demand from traffic inputs |
| `POST` | `/api/optimize` | Runs ML prediction + PuLP MILP cost optimization |
| `POST` | `/api/optimize/scenario` | Runs preset scenario (high/low traffic) |
| `GET` | `/api/resources` | Simulated instance catalog & pricing |
| `GET` | `/api/recommendations` | Prioritized optimization recommendations |
| `POST` | `/api/generate-data` | Regenerates fresh dataset and retrains model |
| `GET` | `/api/research` | Research methodology & AWS blueprint |

### Example Optimization Request:
```bash
curl -X POST "http://localhost:8000/api/optimize" \
  -H "Content-Type: application/json" \
  -d '{
    "cpu_utilization": 42.5,
    "memory_utilization": 38.0,
    "network_usage": 55.0,
    "request_count": 4800,
    "active_users": 420,
    "current_instances": 8,
    "current_instance_type": "medium",
    "safety_margin": 0.15
  }'
```

---

## ⏱ 2-Minute Teacher Demonstration Flow

Follow this exact walkthrough during your viva or presentation:

1. **Open the Dashboard (`http://localhost:5173`):**
   - Point out the **KPI Cards**: Explain that the baseline cluster is currently over-provisioned with 8 static Medium instances costing **\$288.00/month** at low **22.5% CPU utilization**.
2. **Click "Run AI Optimization" (Large Gradient Button):**
   - Explain what happens under the hood: The Random Forest model forecasts required compute cores, and PuLP's integer solver computes the cheapest instance configuration.
   - Show the **Before vs After Visual Card**: The cluster is right-sized to 5 Small instances, slashing monthly costs to **\$90.00/month** (a **68.8% cost cut** saving **\$198.00/month**), while preserving a **+15% reliability buffer**.
3. **Demonstrate Traffic Scenarios (Header Buttons):**
   - Click **"High-Traffic Demo"**: Show how the system accommodates a sudden surge (13,500 requests) by scaling to larger capacity nodes while still cutting waste.
   - Click **"Low-Traffic Demo"**: Show how off-peak night traffic allows scaling down to 1-2 nodes, saving up to 75%.
4. **Navigate to "Workload Prediction" Page:**
   - Show the **Random Forest evaluation metrics** ($R^2 = 98.5\%$, $\text{MAE} = 0.15$).
   - Show the **Actual vs Predicted Workload Curve** comparing the test set ground truth against model predictions.
5. **Navigate to "Resource Optimizer" Page:**
   - Adjust the **Safety Headroom Slider** (e.g. from 15% to 25%) and click "Calculate Optimal Allocation" to demonstrate mathematical responsiveness.
6. **Navigate to "Research & Methodology" Page:**
   - Walk through the **Mathematical MILP Formulation** and the **AWS Production Integration Blueprint** (CloudWatch $\rightarrow$ ML Predictor $\rightarrow$ PuLP Solver $\rightarrow$ EC2 Auto-Scaling Group).

---

## 🎓 10 Likely Viva Questions & Answers

### Q1: Why use Machine Learning for resource allocation instead of standard AWS threshold-based autoscaling?
**A:** Traditional autoscaling is *reactive*: it only triggers after average CPU/memory exceeds a high threshold (e.g., 75% for 3 consecutive minutes). During sudden traffic surges, virtual machine spin-up latency (2–5 minutes) can cause service degradation or dropped requests. Our ML predictor is *proactive*: it learns diurnal traffic patterns and request volume correlations to forecast required compute *before* nodes become saturated.

### Q2: What optimization technique is used, and why did you choose PuLP?
**A:** We use **Mixed Integer Linear Programming (MILP)** formulated using **PuLP** and solved with the **Coin-OR CBC Solver**. We chose PuLP because cloud server counts are strictly non-negative integers ($x_i \in \mathbb{Z}_{\ge 0}$). MILP provides mathematically provable global optimality in milliseconds, unlike heuristic search methods or continuous gradient descent which may get trapped in local minima or produce fractional server counts.

### Q3: Why is a safety buffer necessary, and how is it integrated into the optimization problem?
**A:** If we provision resources to meet *only* the exact predicted demand, any transient traffic spike or prediction variance could cause 100% CPU saturation and violate SLAs. We incorporate a **15%–20% safety headroom margin** directly into the optimization constraints:
$$\sum \text{vCPU}_i \cdot x_i \ge \text{Predicted\_CPU} \times (1 + \alpha)$$
This guarantees that 15% spare capacity is always reserved.

### Q4: Which machine learning algorithm did you use, and why?
**A:** We implemented `RandomForestRegressor` with 100 decision trees. Random Forest is an ensemble method that handles non-linear interactions between multiple traffic features (active users, requests, network throughput) without overfitting. It supports multi-target regression, requires minimal feature scaling, and yields explainable feature importances.

### Q5: What evaluation metrics did you use to validate the ML model?
**A:** We evaluated the model on an 80/20 train/test split using:
- **Coefficient of Determination ($R^2$):** Measures goodness-of-fit ($R^2 \approx 0.985$, indicating the model explains 98.5% of variance).
- **Mean Absolute Error (MAE):** Measures average magnitude of errors ($\approx 0.154$).
- **Root Mean Squared Error (RMSE):** Penalizes larger deviations ($\approx 0.256$).

### Q6: How does the system handle heterogeneous vs homogeneous instance clusters?
**A:** In heterogeneous mode, the PuLP MILP solver is free to combine different instance sizes (e.g., Small + Medium) to achieve the tightest mathematical bin-packing. In homogeneous mode, the optimizer evaluates each instance family independently and selects the cheapest uniform cluster, which DevOps teams often prefer for operational simplicity.

### Q7: Why does the demo use simulated pricing rather than live AWS credentials?
**A:** Mandating live AWS credentials would introduce security risks, potential billing charges for examiners, and external dependency failures during evaluation. To ensure zero-friction, deterministic demonstration, the platform uses simulated pricing benchmarked directly against the AWS EC2 `c5` compute family. We also provide an architecture blueprint detailing how live CloudWatch and Boto3 SDK APIs connect to the system.

### Q8: How would this system connect to an actual AWS production environment?
**A:** Amazon CloudWatch Metric Streams collect CPU, memory, and Application Load Balancer request metrics every 60 seconds. A containerized microservice ingests these metrics, runs ML prediction and PuLP optimization, and invokes the AWS SDK (`boto3`) to update the target capacity or launch template of an **EC2 Auto Scaling Group (ASG)**.

### Q9: Could this system be used with Kubernetes?
**A:** Yes. In Kubernetes, rather than adjusting virtual machines, the optimizer would output target CPU and memory requests/limits for Pods, or feed custom metrics into a **Kubernetes Horizontal Pod Autoscaler (HPA)** or **Vertical Pod Autoscaler (VPA)**.

### Q10: What are the primary academic limitations of this prototype?
**A:** The prototype evaluates on synthetic time-series telemetry data with modeled diurnal and surge patterns, uses simulated pricing without factoring in multi-region data egress or spot instance interruption risks, and does not model network latency across Availability Zones.

---

## ⚖️ Research Integrity & Limitations

- **Synthetic Dataset:** All historical data is synthetically generated with realistic statistical distributions and reproducible random seeds.
- **Simulated Cloud Pricing:** All pricing figures are simulated approximations based on AWS EC2 benchmarks for demonstration purposes.
- **Scope:** This system is an academic research prototype designed to demonstrate algorithmic feasibility and cost reduction.
#   c l o u d - r e s o u r c e - o p t i m i z a t i o n - p l a t e f o r m  
 