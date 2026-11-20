"""
AI-Based Cloud Resource Optimization Platform
Main FastAPI Application Entrypoint
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router as api_router
from .ml.dataset import save_default_dataset
from .ml.model import get_predictor
from .services.analytics_service import get_analytics_service

app = FastAPI(
    title="AI-Based Cloud Resource Optimization Platform",
    description="Intelligent cloud resource allocation system minimizing operational costs using Machine Learning and PuLP MILP Optimization.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend and development environments
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router, prefix="/api")

@app.on_event("startup")
def startup_event():
    """Ensures synthetic dataset is present and ML model is initialized on startup."""
    print("Initializing AI Cloud Resource Optimizer service...")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_csv = os.path.join(base_dir, "data", "cloud_usage.csv")
    
    if not os.path.exists(data_csv):
        print(f"Data file not found at {data_csv}. Generating initial synthetic dataset...")
        save_default_dataset(data_csv)

    predictor = get_predictor()
    if predictor.model is None or predictor.metrics is None:
        print("ML model artifacts not found. Training initial model...")
        analytics = get_analytics_service()
        df = analytics.get_dataframe()
        predictor.train_and_evaluate(df)
        print("Initial ML model trained and ready.")
    else:
        print("Loaded pre-trained ML model successfully.")

@app.get("/")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "AI-Based Cloud Resource Optimization Platform",
        "version": "1.0.0",
        "mode": "Demo / Research Prototype",
        "docs": "/docs",
        "endpoints": {
            "dashboard": "/api/dashboard",
            "usage": "/api/usage",
            "ml_metrics": "/api/ml/metrics",
            "ml_predict": "/api/ml/predict",
            "optimize": "/api/optimize",
            "optimize_scenario": "/api/optimize/scenario",
            "resources": "/api/resources",
            "recommendations": "/api/recommendations",
            "research": "/api/research"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
