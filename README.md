# AI-Based Cloud Resource Optimization Platform

A research-oriented cloud capacity planning prototype that combines **workload forecasting** with a **cost-aware resource allocator**. The repository includes a FastAPI backend, a React + Vite dashboard, a Streamlit research interface, offline datasets and container/orchestration examples.

> **Important scope note:** This is an offline research/demo prototype. It does not connect to an AWS account, provision live cloud instances or generate real cloud billing data. The AWS/Kubernetes integration material is an architectural blueprint, not an active cloud control plane.

## Problem

Static capacity planning can leave compute resources under-utilized, while reactive scaling may respond after demand has already increased. This project explores forecasting demand ahead of a provisioning delay and selecting a lower-cost capacity mix with a safety margin.

## Implemented pipeline

```text
Historical / generated workload data
              |
              v
Feature extraction (12 demand lags + time features)
              |
              v
HistGradientBoostingRegressor
              |
              v
Forecast + validation-derived safety margin
              |
              v
Reserved / On-Demand / Spot capacity allocator
              |
              v
Cost, capacity and SLA-oriented analytics
              |
              v
FastAPI + React dashboard / Streamlit research UI
```

### Forecasting

The backend uses scikit-learn's `HistGradientBoostingRegressor` with 200 iterations and a learning rate of 0.08. Its feature set includes:

- 12 previous demand observations.
- Cyclical hour-of-day features for the current and forecast timestamps.
- Day-of-week information.
- A two-step look-ahead horizon in the five-minute control-interval experiment.

A validation residual quantile is used to derive a safety margin. The saved metrics artifact currently records the following experiment results:

| Metric | Stored result |
|---|---:|
| MAPE | 3.26% |
| RMSE | 6.06 vCPU |
| MAE | 3.21 |
| R² | 0.985 |

These are repository-stored experiment metrics, not independently reproduced in this README. Re-run the training/evaluation pipeline before using them as benchmark claims.

### Resource allocation

The backend optimizer models three capacity cost tiers:

- **Reserved:** baseline capacity derived from the workload experiment.
- **On-Demand:** remaining capacity required to meet the target.
- **Spot:** a capped portion of excess capacity with an interruption assumption.

The allocator is implemented in `backend/app/optimization/optimizer.py`. Although PuLP appears in the Python dependency list and the research materials discuss optimization formulations, the current runtime allocator should be described from this implementation—not as a verified live MILP solver or cloud provisioning system.

## Technology stack

| Area | Technology |
|---|---|
| API | Python, FastAPI, Uvicorn, Pydantic |
| Forecasting | pandas, NumPy, scikit-learn, joblib |
| Allocation | Python cost/capacity allocation logic |
| Frontend | React 18, Vite, Recharts, Tailwind CSS |
| Research UI | Streamlit |
| Deployment examples | Docker, Docker Compose, Kubernetes manifests |

## Repository map

```text
backend/
  app/
    api/             # FastAPI routes
    ml/              # Workload features and forecasting
    optimization/    # Capacity allocation and simulation
    services/        # Analytics and recommendations
  data/              # Workload data
frontend/            # React + Vite dashboard
streamlit_app/       # Streamlit research interface
ml/                  # Saved model artifacts and training script
kubernetes/          # Example deployment manifests
ARCHITECTURE.md      # Detailed research architecture
PROJECT_REPORT.md    # Project/research report
docker-compose.yml
```

## Run locally

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### 1. Start the FastAPI backend

From the repository root:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

API documentation: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Start the React dashboard

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal. The dashboard API base URL must target the backend at port 8000.

### 3. Run the Streamlit research interface

In a separate terminal, with the Python environment active:

```bash
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
```

Streamlit starts on its default local port (usually 8501).

## API surface

The FastAPI application mounts its routes under `/api`. The documented capabilities include dashboard analytics, usage data, model metrics, workload prediction, resource optimization, scenarios, resource catalog and recommendations.

Use the live OpenAPI page at `/docs` as the source of truth for request schemas and current route availability.

## Reproducibility and research integrity

- The repository contains workload CSVs and saved model artifacts. Inspect their provenance and generation process before describing them as unmodified production telemetry.
- Benchmark outputs are simulation/research results; they are not a claim of savings achieved on a live cloud account.
- The AWS architecture in research documentation is a proposed integration path.
- The current FastAPI CORS configuration is permissive for a prototype and must be restricted before internet-facing deployment.
- Reproduce model metrics and allocation comparisons from a clean environment before quoting them in a paper, resume or interview.

## Next engineering improvements

- Add deterministic training/evaluation commands and a single source of truth for metrics.
- Add tests for forecast feature generation, allocator constraints and API validation.
- Tighten CORS and add configuration-driven origins.
- Add CI for Python tests and frontend builds.
- Separate the conceptual cloud integration blueprint from implemented runtime behavior.

## Links

- [Architecture](./ARCHITECTURE.md)
- [Project report](./PROJECT_REPORT.md)
- [Source repository](https://github.com/Sftengritesh/cloud-resource-optimization-plateform)
