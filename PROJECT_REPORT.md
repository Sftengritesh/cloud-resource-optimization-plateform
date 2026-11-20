# AI-Based Cloud Resource Optimization Platform: Research Report

**Project Title:** AI-Based Cloud Resource Optimization Platform  
**Authors:**  
1. **Sujeet Kumar** (`sujeetkumarstm2002@gmail.com`)  
2. **Ritik Kumar** (`ritikyadav55079@gmail.com`)  
3. **Abhijeet Anand** (`abhijeetanand475@gmail.com`)  
4. **Varun Katwal** (`varunkatwal3@gmail.com`)  
**Department:** Computer Science and Engineering  
**Institution:** Chandigarh University, Mohali-140413, Punjab, India  

---

## 1. Abstract
Cloud providers offer reserved, on-demand, and spot capacity. The optimal mix should be decided by operators, taking into account demand uncertainty and provisioning delays. Threshold-based autoscaling only scales based on current load, while forecasting studies rarely evaluate cost and service level agreement (SLA) implications. This research presents a lightweight, forecasting-oriented, and cost-aware allocator that predicts demand one provisioning delay in advance using a gradient-boosted decision tree model, sets the safety margin based on validation residuals, and allocates capacity across 3 purchase tiers based on price. 

The method is evaluated on a public Azure Functions production trace and a synthetic bursty workload, compared against static peak provisioning and threshold autoscaling, with ablations isolating the impacts of forecasting and spot usage. On the real Azure Functions trace, operational cost was reduced by **40.2%** compared to the tuned threshold 80% policy and **51.3%** compared to static provisioning, while achieving an average resource utilization of **87.6%**. Relative to the same allocator without forecasting, predictive lookahead reduced SLA-violation steps by **70%** (0.51% vs 1.71%).

---

## 2. Introduction & Background
Cloud computing allows organizations to add compute power on demand and pay only for utilized resources. However, elasticity introduces provisioning challenges: under-provisioning leads to SLA violations, while over-provisioning inflates operational expenditure. Providers supply three distinct purchase options:
1. **Reserved Instances:** Lowest cost with long-term commitments.
2. **On-Demand Instances:** High flexibility and reliability at standard rates.
3. **Spot Instances:** Steep discounts (up to 70%–80%) but subject to unpredictable preemption.

Existing autoscaling systems in production rely predominantly on reactive threshold rules (e.g., Kubernetes Horizontal Pod Autoscaler). These suffer from actuator delays (2–10 minutes) when provisioning virtual machines or nodes, causing transient performance degradation during flash traffic surges.

---

## 3. Problem Statement & Mathematical Formulation

### 3.1 Time Discretization & Control Loop
Time is discretized into 5-minute control intervals ($t = 1, 2, \dots, T$). At each time step $t$, the controller observes demand $d_t$ (in vCPUs) and determines capacity targets across 3 purchase tiers:
- $R$: Reserved capacity (fixed long-term base)
- $O_t$: On-Demand capacity
- $S_t$: Spot capacity

### 3.2 Provisioning Latency & Interruption Modeling
Capacity scale-up is subject to a provisioning delay $L = 2$ control intervals (10 minutes), while scale-down is executed immediately. Spot instances are subject to random interruptions modeled as a binomial process:
$$I_t \sim \text{Binomial}(S_t, \rho)$$
where $\rho = 0.004$ represents the per-unit interruption probability per step.

The effective capacity available at step $t$ is:
$$K_t = R + O_t + S_t - I_t$$

### 3.3 Cost Function
$$\text{Minimize } \text{Cost} = \sum_{t=1}^{T} \left( p_r R + p_o O_t + p_s S_t \right) \cdot \text{stepsize}$$
where $\text{stepsize} = \frac{5}{60}$ hours, and unit prices are:
- $p_o = \$0.048$ / vCPU-hr (On-Demand)
- $p_r = 0.62 \cdot p_o = \$0.02976$ / vCPU-hr (Reserved, 38% discount)
- $p_s = 0.30 \cdot p_o = \$0.01440$ / vCPU-hr (Spot, 70% discount)

An SLA violation is recorded whenever demand exceeds effective capacity ($d_t > K_t$).

---

## 4. Proposed Methodology

### 4.1 Workload Forecasting Engine
To counter the $L = 2$ step provisioning delay, demand at $t+L$ is forecasted using a 200-estimator Gradient-Boosted Decision Tree Regressor (`HistGradientBoostingRegressor`) with a learning rate of 0.08. 

The model takes 17 feature dimensions:
1. Last 12 historical demand values: $[d_t, d_{t-1}, \dots, d_{t-11}]$
2. Sine and cosine encodings of the hour of day at time $t$
3. Sine and cosine encodings of the hour of day at time $t+L$
4. Day of the week ($0$ to $6$)

The model is fitted on the first 80% of the training period. The residuals on the remaining 20% validation set ($e_v = d_{v+L} - \hat{d}_{v+L}$) parameterize the safety margin $\delta$:
$$\delta = \text{Quantile}(e_v, q)$$
where $q = 0.999$ ensures simulated validation SLA violations do not exceed 1.0%. The model is subsequently refitted across the full training dataset.

### 4.2 3-Tier Cost-Aware Capacity Allocation
1. **Required Target Capacity:**
   $$D_t = \lceil \hat{d}_{t+L} + \delta \rceil$$
2. **Reserved Base Allocation ($R$):** Sized at the 25th percentile of the training requirement ($\approx 87.2$ vCPU).
3. **Excess Sizing ($E_t$):**
   $$E_t = \max(D_t - R, 0)$$
4. **Spot Tier Sizing ($S_t$):**
   $$S_t = \lfloor 0.40 \cdot E_t \rfloor \quad (\text{Spot preemption exposure capped at 40\%})$$
5. **On-Demand Tier Sizing ($O_t$):**
   $$O_t = E_t - S_t$$

---

## 5. Experimental Datasets

1. **Azure Functions 2019 Trace (Real Production Telemetry):**
   - 14 consecutive days of invocation telemetry resampled to 5-minute intervals (4,032 steps).
   - Normalized so that training period mean = 120 vCPU.
   - Days 1–7 (2,016 steps): 80% Training (1,613 steps) and 20% Validation (403 steps).
   - Days 8–14 (2,016 steps): Holdout Test Week.
   - Forecaster test accuracy: **MAPE = 3.26%**, **RMSE = 6.06 vCPU**.

2. **Synthetic Stress Workload:**
   - 28 days (8,064 steps) evaluated across 5 random seeds.
   - Base load 120 vCPU, diurnal oscillations, 35-vCPU weekend dip, Gaussian noise ($\sigma = 8$), and 56 stochastic bursts (+40 to +110 vCPU lasting 3–11 steps).

---

## 6. Experimental Results & Discussion

### 6.1 Real-Trace Comparison (Azure Functions Test Week, Days 8–14)

| Policy | Cost (USD) | SLA Violations (%) | Resource Utilization (%) | Scaling Actions | Unmet Demand (%) |
|---|---|---|---|---|---|
| **Static-Peak** | \$1441.4 | 0.20% | 65.1% | 0 | 0.038% |
| **Reactive-HPA (60%)** | \$1564.0 | 0.05% | 61.3% | 1864 | 0.009% |
| **Reactive-HPA (80%)** | \$1173.8 | 0.10% | 81.7% | 1823 | 0.042% |
| **Opt. (no forecast)** | \$699.4 | 1.71% | 87.2% | 1782 | 0.380% |
| **Proposed (no spot)** | \$759.1 | 0.50% | 86.9% | 1740 | 0.101% |
| **Proposed (ML+Opt)** | **\$701.8** | **0.51%** | **87.6%** | **1744** | **0.103%** |

### 6.2 Key Research Takeaways:
1. **Substantial Cost Savings:** Proposed (ML+Opt) saved **40.2%** over tuned Reactive-HPA 80% (\$701.8 vs \$1173.8) and **51.3%** over Static-Peak (\$701.8 vs \$1441.4).
2. **Predictive Lookahead Impact:** Forecasting reduced SLA violation steps by **70%** compared to reactive tier allocation without forecasting (0.51% vs 1.71%).
3. **Transient Capacity Value:** Spot allocation capped at 40% reduced costs by 7.5% on real trace and 21.0% on synthetic stress workload without compromising SLA stability.
4. **Operational Stability:** The method produced fewer scaling actions (1,744) than reactive baselines (1,823 and 1,864), reducing actuator churn.

---

## 7. Safety Margin Sensitivity Analysis (Test Week)

| Quantile ($q$) | Cost (USD) | SLA Violation Rate (%) | Operational Profile |
|---|---|---|---|
| $q = 0.950$ | \$646.8 | 8.42% | Aggressive cost cut, high SLA risk |
| $q = 0.970$ | \$654.5 | 5.80% | Moderate-low safety headroom |
| $q = 0.990$ | \$669.2 | 3.31% | Balanced operating trade-off |
| $q = 0.995$ | \$685.4 | 1.62% | Conservative headroom |
| **$q = 0.999$** | **\$701.8** | **0.51%** | **Optimal validation-selected target ($\le 1.0\%$)** |
| $q = 1.000$ | \$708.2 | 0.45% | Maximum residual buffer |

---

## 8. Conclusion
This research proves that coupling GBDT-based forward workload prediction with multi-tier capacity allocation (Reserved, On-Demand, Spot) solves the core cloud elasticity dilemma. The allocation strategy provides the primary financial savings (40.2%–51.3%), while predictive lookahead prevents provisioning delays, reducing SLA violations by 70%.

---

## 9. References
1. M. Armbrust et al., "A view of cloud computing," *Communications of the ACM*, vol. 53, no. 4, pp. 50–58, 2010.
2. S. Chaisiri, B.-S. Lee, and D. Niyato, "Optimization of resource provisioning cost in cloud computing," *IEEE Trans. Serv. Comput.*, vol. 5, no. 2, pp. 164–177, 2012.
3. T. Lorido-Botran, J. Miguel-Alonso, and J. A. Lozano, "A review of auto-scaling techniques for elastic applications in cloud environments," *J. Grid Comput.*, vol. 12, no. 4, pp. 559–592, 2014.
4. T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. ACM SIGKDD*, 2016.
5. M. Shahrad et al., "Serverless in the wild: Characterizing and optimizing the serverless workload at a large cloud provider," in *Proc. USENIX ATC*, 2020.
