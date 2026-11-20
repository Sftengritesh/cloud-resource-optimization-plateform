"""
Simple runner for the AI Cloud Resource Optimization Platform Backend.
Usage:
    python run_backend.py
"""
import sys
import os
import uvicorn

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.abspath(__file__))
    backend_path = os.path.join(project_root, "backend")
    
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    if backend_path not in sys.path:
        sys.path.insert(0, backend_path)
        
    # Ensure subprocesses spawned by uvicorn reload inherit the paths
    existing_ppath = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = f"{project_root}{os.pathsep}{backend_path}{os.pathsep}{existing_ppath}"
    
    print("=" * 60)
    print("Starting AI Cloud Resource Optimizer Backend (FastAPI)...")
    print("API will be available at: http://localhost:8000")
    print("API Documentation at:     http://localhost:8000/docs")
    print("=" * 60)
    
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
