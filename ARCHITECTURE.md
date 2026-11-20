# System Architecture & Technical Design

## 1. High-Level System Overview

The **AI-Based Cloud Resource Optimization Platform** implements the research methodology and architecture introduced in the paper:

> **"AI-Based Cloud Resource Optimization Platform"**  
> *Authors:* Sujeet Kumar, Ritik Kumar, Abhijeet Anand, Varun Katwal  
> *Affiliation:* Department of Computer Science and Engineering, Chandigarh University  

Instead of threshold-based reactive autoscaling that scales only on current load, the platform features a lightweight, forecasting-oriented, and cost-aware allocator. It forecasts demand one provisioning delay in advance ($L = 2$ steps, 10 minutes) using a Gradient-Boosted Decision Tree (GBDT) regressor, parameterizes safety margins based on validation residuals, and optimizes capacity across **3 purchase tiers (Reserved, On-Demand, Spot)** based on pricing and interruption probabilities.

```mermaid
flowchart TD
    subgraph Data Layer
        A["Azure Functions 2019 Trace (4,032 5-min intervals)"] --> B["Feature Extractor (12 Lags, Sin/Cos Hour, Day-of-Week)"]
    end

    subgraph Intelligence Layer
        B -->|Lagged Features & Cyclical Encodings| C["200-Estimator GBDT Regressor (lr=0.08)"]
        C -->|Forecasted Demand d_hat(t+L)| D["Quantile Safety Margin Tuner (q=0.999)"]
        D -->|Target Capacity D_t = ceil(d_hat + delta)| E["3-Tier Cost-Aware Capacity Allocator"]
    end

    subgraph Allocation & Optimization Layer
        E -->|25th Percentile Base| R["Reserved Tier (p_r = $0.0298/hr)"]
        E -->|Excess S_t <= 0.40 * E_t| S["Spot Tier (p_s = $0.0144/hr, rho=0.004)"]
        E -->|Remaining Top-up O_t| O["On-Demand Tier (p_o = $0.048/hr)"]
        R & S & O --> K["Effective Capacity K_t = R + O_t + S_t - I_t"]
    end

    subgraph Presentation & API Layer
        K --> H["FastAPI Backend (/api/dashboard, /api/benchmark)"]
        H --> I["React + Vite Telemetry & Research Dashboard"]
    end
```

---

## 2. Component Breakdown

### 2.1 Workload Telemetry & Datasets
- **Module**: `backend/app/ml/dataset.py`
- **Primary Dataset (Real Production Trace)**:
  - **Azure Functions 2019 Trace**: 14 days resampled to 5-minute control intervals (4,032 steps).
  - Normalized mean throughout training period = 120 vCPU.
  - Days 1–7 (2,016 steps): 80% Training (1,613 steps) and 20% Validation (403 steps).
  - Days 8–14 (2,016 steps): Test week holdout.
- **Secondary Dataset (Synthetic Stress Workload)**:
  - 28 days (8,064 steps) across 5 seeds.
  - Base load 120 vCPU + diurnal components + 35-vCPU weekend reduction + Gaussian noise ($\sigma = 8$) + 56 random bursts (+40 to +110 vCPU for 3–11 steps).

### 2.2 Machine Learning Forecaster
- **Module**: `backend/app/ml/model.py`
- **Algorithm**: 200-estimator Gradient-Boosted Decision Tree Regressor (`HistGradientBoostingRegressor(max_iter=200, learning_rate=0.08, random_state=42)`).
- **Lookahead Horizon**: $L = 2$ control intervals (10 minutes) before provisioning actuation.
- **Input Features (17 Dimensions)**:
  1. Last 12 demand values ($d_t, d_{t-1}, \dots, d_{t-11}$)
  2. $\sin(2\pi \cdot \text{hour}_t / 24)$ and $\cos(2\pi \cdot \text{hour}_t / 24)$
  3. $\sin(2\pi \cdot \text{hour}_{t+L} / 24)$ and $\cos(2\pi \cdot \text{hour}_{t+L} / 24)$
  4. Day of the week (0 to 6)
- **Validation Safety Margin**:
  - Residuals on the validation set ($e_v = d_{v+L} - \hat{d}_{v+L}$) parameterize safety margin $\delta$.
  - Quantile $q = 0.999$ chosen such that simulated validation SLA violations $\le 1.0\%$.
- **Test Performance**:
  - **MAPE**: 3.26% (31% improvement over last-value baseline).
  - **RMSE**: 6.06 vCPU.

### 2.3 3-Tier Cost-Aware Allocation
- **Module**: `backend/app/optimization/optimizer.py` and `backend/app/optimization/simulator.py`
- **Pricing Model**:
  - On-Demand price: $p_o = \$0.048$ / vCPU-hr
  - Reserved price: $p_r = 0.62 \cdot p_o = \$0.02976$ / vCPU-hr (38% discount)
  - Spot price: $p_s = 0.30 \cdot p_o = \$0.01440$ / vCPU-hr (70% discount)
- **Formulation**:
  $$D_t = \lceil \hat{d}_{t+L} + \delta \rceil$$
  $$R = \text{Percentile}_{25}(\text{Training Demand}) \approx 87.2 \text{ vCPU}$$
  $$E_t = \max(D_t - R, 0)$$
  $$S_t = \lfloor 0.40 \cdot E_t \rfloor \quad (\text{Spot preemption cap at 40\%})$$
  $$O_t = E_t - S_t$$
  $$K_t = R + O_t + S_t - I_t, \quad I_t \sim \text{Binomial}(S_t, \rho=0.004)$$
  $$\text{Cost} = \sum_{t} (p_r R + p_o O_t + p_s S_t) \cdot \left(\frac{5}{60}\right)$$

---

## 3. Published Research Results

### Table I: Real-Trace Comparison (Azure Functions Test Week, Days 8–14)
| Policy | Cost (USD) | SLA Violations (%) | Resource Utilization (%) | Scaling Actions |
|---|---|---|---|---|
| **Static-Peak** | \$1441.4 | 0.20% | 65.1% | 0 |
| **Reactive-HPA (60%)** | \$1564.0 | 0.05% | 61.3% | 1864 |
| **Reactive-HPA (80%)** | \$1173.8 | 0.10% | 81.7% | 1823 |
| **Opt. (no forecast)** | \$699.4 | 1.71% | 87.2% | 1782 |
| **Proposed (no spot)** | \$759.1 | 0.50% | 86.9% | 1740 |
| **Proposed (ML+Opt)** | **\$701.8** | **0.51%** | **87.6%** | **1744** |

**Key Findings:**
- 40.2% cost reduction over tuned Reactive-HPA (80%) policy (\$701.8 vs \$1173.8).
- 51.3% cost reduction over Static-Peak provisioning (\$701.8 vs \$1441.4).
- Forecasting reduced SLA violation steps by 70% (from 1.71% to 0.51%).
- Utilization reached 87.6% with 1744 scaling actions.

---

## 4. Production Integration Blueprint (AWS & Kubernetes)

```mermaid
flowchart LR
    A["Kubernetes / AWS EKS Pods"] -->|CloudWatch Metric Streams| B["Amazon CloudWatch"]
    B -->|1-min Invocations & CPU| C["FastAPI Prediction Microservice"]
    C -->|GBDT Forecast d_hat(t+2)| D["3-Tier Allocator Engine"]
    D -->|Target R, Ot, St| E["AWS EventBridge / Lambda Controller"]
    E -->|Update Desired Capacity| F["EC2 Auto Scaling Groups (Mixed Instances)"]
    F -->|Provision / Terminate Nodes| A
```
