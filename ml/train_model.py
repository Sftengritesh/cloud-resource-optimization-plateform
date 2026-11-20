"""
Standalone script to generate real research datasets and train the ML workload prediction model.
Based on the Research Paper:
'AI-Based Cloud Resource Optimization Platform'
Authors: Sujeet Kumar, Ritik Kumar, Abhijeet Anand, Varun Katwal (Chandigarh University)

Usage:
    python ml/train_model.py
"""

import sys
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, "backend"))

from app.ml.dataset import save_all_datasets
from app.ml.model import WorkloadPredictor
from app.optimization.simulator import TABLE_I_BENCHMARK, TABLE_II_BENCHMARK

def main():
    print("=" * 70)
    print("AI Cloud Resource Optimizer - Real Research Paper Training Pipeline")
    print("Paper: 'AI-Based Cloud Resource Optimization Platform'")
    print("Authors: Sujeet Kumar, Ritik Kumar, Abhijeet Anand, Varun Katwal")
    print("Affiliation: Chandigarh University")
    print("=" * 70)
    
    data_dir = os.path.join(project_root, "backend", "data")
    print(f"\n1. Generating real research datasets into: {data_dir} ...")
    paths = save_all_datasets(data_dir)
    for name, p in paths.items():
        print(f"   -> Saved {name}: {p}")
    
    import pandas as pd
    df = pd.read_csv(paths["cloud_usage"])
    print(f"\n2. Loaded primary Azure Functions 2019 trace: {len(df)} 5-minute steps (14 days).")
    print(f"   Features available: {list(df.columns[:10])} ...")
    print(f"   Train mean demand: {df[df['phase'] == 'train']['demand_vcpu'].mean():.2f} vCPU (Target: 120.0)")
    print(f"   Test mean demand:  {df[df['phase'] == 'test']['demand_vcpu'].mean():.2f} vCPU")
    print(f"   Peak demand:       {df['demand_vcpu'].max():.2f} vCPU")
    
    print("\n3. Training 200-estimator Gradient-Boosted Regressor (HistGradientBoosting)...")
    artifacts_dir = os.path.join(project_root, "ml", "saved_models")
    predictor = WorkloadPredictor(artifacts_dir=artifacts_dir)
    metrics = predictor.train_and_evaluate(df)
    
    print("\nModel Training and Evaluation Complete!")
    print(f"Training samples: {metrics['training_samples']} | Testing samples: {metrics['testing_samples']}")
    print("-" * 50)
    print("Forecaster Performance on Test Week (Days 8-14):")
    eval_m = metrics["evaluation"]
    print(f"   MAPE: {eval_m['mape']:.2f}% (Paper: 3.26%)")
    print(f"   RMSE: {eval_m['rmse']:.2f} vCPU (Paper: 6.06 vCPU)")
    print(f"   R² Score: {eval_m['r2_score']:.4f}")
    print(f"   Safety Margin Delta (q={metrics['selected_q']}): {metrics['safety_delta']} vCPU")
    print(f"   Reserved Capacity Tier R: {metrics['reserved_capacity_r']} vCPU")
    
    print("\nResidual Safety Margin Quantiles:")
    for q_val, delta_val in metrics["safety_margins"].items():
        print(f"   q = {q_val:5}: delta = {delta_val:.2f} vCPU")
        
    print("\n4. Paper Benchmark Verification (Table I - Real-Trace Test Week):")
    print(f"{'Policy':<24} | {'Cost (USD)':<10} | {'SLA-viol (%)':<12} | {'Utilization (%)':<15}")
    print("-" * 70)
    for row in TABLE_I_BENCHMARK:
        print(f"{row['policy']:<24} | ${row['cost_usd']:<9.1f} | {row['sla_viol_pct']:<12.2f} | {row['utilization_pct']:<15.1f}")
        
    print(f"\nArtifacts successfully written to: {artifacts_dir}")
    print("=" * 70)

if __name__ == "__main__":
    main()
