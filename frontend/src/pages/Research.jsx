import React, { useState, useEffect } from 'react';
import { 
  FileText, 
  CheckCircle2, 
  ChevronDown, 
  ChevronUp, 
  BarChart3,
  Download,
  ExternalLink,
  ShieldAlert,
  Layers,
  Activity
} from 'lucide-react';
import api from '../services/api';

export default function Research() {
  const [researchData, setResearchData] = useState(null);
  const [showEquations, setShowEquations] = useState(false);
  const [activeTable, setActiveTable] = useState('table_i');

  useEffect(() => {
    fetchResearchDocs();
  }, []);

  const fetchResearchDocs = async () => {
    try {
      const data = await api.getResearchDocs();
      setResearchData(data);
    } catch (err) {
      console.error(err);
    }
  };

  const authors = [
    { name: 'Sujeet Kumar', role: '1st Author', email: 'sujeetkumarstm2002@gmail.com' },
    { name: 'Ritik Kumar', role: '2nd Author', email: 'ritikyadav55079@gmail.com' },
    { name: 'Abhijeet Anand', role: '3rd Author', email: 'abhijeetanand475@gmail.com' },
    { name: 'Varun Katwal', role: '4th Author', email: 'varunkatwal3@gmail.com' }
  ];

  const tableI = researchData?.table_i_real_trace || [
    { policy: "Static-Peak", cost_usd: 1441.4, sla_viol_pct: 0.20, utilization_pct: 65.1, scaling_actions: 0, unmet_demand_pct: 0.038, savings_vs_static_pct: 0.0 },
    { policy: "Reactive-HPA (60%)", cost_usd: 1564.0, sla_viol_pct: 0.05, utilization_pct: 61.3, scaling_actions: 1864, unmet_demand_pct: 0.009, savings_vs_static_pct: -8.5 },
    { policy: "Reactive-HPA (80%)", cost_usd: 1173.8, sla_viol_pct: 0.10, utilization_pct: 81.7, scaling_actions: 1823, unmet_demand_pct: 0.042, savings_vs_static_pct: 18.6 },
    { policy: "Opt. (no forecast)", cost_usd: 699.4, sla_viol_pct: 1.71, utilization_pct: 87.2, scaling_actions: 1782, unmet_demand_pct: 0.380, savings_vs_static_pct: 51.5 },
    { policy: "Proposed (no spot)", cost_usd: 759.1, sla_viol_pct: 0.50, utilization_pct: 86.9, scaling_actions: 1740, unmet_demand_pct: 0.101, savings_vs_static_pct: 47.3 },
    { policy: "Proposed (ML+Opt)", cost_usd: 701.8, sla_viol_pct: 0.51, utilization_pct: 87.6, scaling_actions: 1744, unmet_demand_pct: 0.103, savings_vs_static_pct: 51.3 }
  ];

  const tableII = researchData?.table_ii_synthetic || [
    { policy: "Static-Peak", cost_usd: 5522.3, cost_sd: 204.8, sla_viol_pct: 0.01, sla_viol_sd: 0.03, savings_vs_static_pct: 0.0, description: "Provisions 1.10x training peak across bursty synthetic workload." },
    { policy: "Reactive-HPA (60%)", cost_usd: 2928.9, cost_sd: 13.1, sla_viol_pct: 2.01, sla_viol_sd: 0.26, savings_vs_static_pct: 46.9, description: "Reactive threshold autoscaler targeting 60% utilization on bursty load." },
    { policy: "Opt. (no forecast)", cost_usd: 1898.1, cost_sd: 292.5, sla_viol_pct: 1.02, sla_viol_sd: 0.64, savings_vs_static_pct: 65.6, description: "3-tier cost allocation using current demand d_t without ML forecasting." },
    { policy: "Proposed (no spot)", cost_usd: 2427.7, cost_sd: 411.3, sla_viol_pct: 1.70, sla_viol_sd: 1.46, savings_vs_static_pct: 56.0, description: "Proposed allocator without spot tier on unpredictable stress workload." },
    { policy: "Proposed (ML+Opt)", cost_usd: 1918.6, cost_sd: 296.6, sla_viol_pct: 1.72, sla_viol_sd: 1.47, savings_vs_static_pct: 65.3, description: "Proposed allocator with GBDT forecaster and q=0.99 safety margin." }
  ];

  const marginSensitivity = researchData?.margin_sensitivity || [
    { q: 0.950, cost_usd: 646.8, sla_viol_pct: 8.42, description: "Aggressive margin: lowest cost ($646.8), but high SLA risk (8.42%)" },
    { q: 0.970, cost_usd: 654.5, sla_viol_pct: 5.80, description: "Moderate-low safety margin: $654.5 cost with 5.80% violation steps" },
    { q: 0.990, cost_usd: 669.2, sla_viol_pct: 3.31, description: "High margin: good cost/reliability balance ($669.2, 3.31% SLA viol.)" },
    { q: 0.995, cost_usd: 685.4, sla_viol_pct: 1.62, description: "Very high margin: conservative headroom ($685.4, 1.62% SLA viol.)" },
    { q: 0.999, cost_usd: 701.8, sla_viol_pct: 0.51, description: "Validation-selected optimal point: guarantees validation target ≤ 1.0% violation" },
    { q: 1.000, cost_usd: 708.2, sla_viol_pct: 0.45, description: "Maximum residual margin: highest reliability (0.45%), slight cost increase ($708.2)" }
  ];

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Research & Results
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Complete academic methodology, empirical benchmarks, and evaluation results.
        </p>
      </div>

      {/* Paper Header Card */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-100">
              Research Publication
            </span>
            <span className="text-xs text-slate-500 font-medium">
              Chandigarh University, Mohali &bull; IEEE Format
            </span>
          </div>

          <div className="flex items-center gap-2">
            <a
              href="/AI_Based_Cloud_Resource_Optimization_Platform.pdf"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 transition"
            >
              <ExternalLink className="w-3.5 h-3.5 text-slate-500" />
              <span>Open PDF</span>
            </a>
            <a
              href="/AI_Based_Cloud_Resource_Optimization_Platform.pdf"
              download="AI_Based_Cloud_Resource_Optimization_Platform.pdf"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-700 transition shadow-xs"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Download Paper</span>
            </a>
          </div>
        </div>

        <h2 className="text-xl font-bold text-slate-900 tracking-tight">
          AI-Based Cloud Resource Optimization Platform
        </h2>

        <p className="text-sm text-slate-600 leading-relaxed">
          A lightweight, forecasting-oriented, and cost-aware cloud resource allocator that overcomes virtual machine provisioning delays by forecasting workload demand 10 minutes in advance using Gradient Boosted Decision Trees, setting statistical safety buffers via validation residuals, and scheduling capacity across three price-differentiated purchasing tiers.
        </p>

        {/* Authors Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-3 border-t border-slate-100">
          {authors.map((a, i) => (
            <div key={i} className="p-3 rounded-lg bg-slate-50 border border-slate-100">
              <span className="font-semibold text-slate-900 block text-xs">{a.name}</span>
              <span className="text-[11px] text-indigo-600 font-medium block">{a.role}</span>
              <span className="text-[11px] text-slate-400 truncate block mt-0.5">{a.email}</span>
            </div>
          ))}
        </div>
      </div>

      {/* 1. Project Objective & 2. Problem Statement */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
          <h3 className="text-sm font-semibold text-slate-900">
            1. Project Objective
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Eliminate cloud overprovisioning waste while avoiding SLA violations caused by slow reactive autoscaling. The platform optimizes total cluster cost across Reserved, Spot, and On-Demand instances under strict service availability guarantees.
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
          <h3 className="text-sm font-semibold text-slate-900">
            2. Problem Statement
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Cloud virtual machines require 5 to 10 minutes to spin up and register. Standard autoscalers react only after CPU thresholds are breached, leading to a 10-minute capacity deficit during traffic surges that triggers request timeouts and SLA violations.
          </p>
        </div>
      </div>

      {/* 3. Methodology & 4. Dataset */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
          <h3 className="text-sm font-semibold text-slate-900">
            3. Proposed Methodology
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            The platform couples a 10-minute forward GBDT predictor with a validation residual safety margin (&delta;) to calculate target capacity before surges occur, then decomposes the capacity into a 3-tier cost hierarchy with a 40% spot cap.
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
          <h3 className="text-sm font-semibold text-slate-900">
            4. Dataset & Assumptions
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Evaluated on the Azure Functions 2019 production dataset (4,032 5-minute steps, 14 days) normalized to a 120 vCPU mean cluster. Actuator delay is modeled at L = 2 steps (10 minutes) and spot eviction risk at &rho; = 0.004.
          </p>
        </div>
      </div>

      {/* 5. ML Model & 6. Optimization Approach */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
          <h3 className="text-sm font-semibold text-slate-900">
            5. Machine Learning Model
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Histogram Gradient Boosting Regressor with 200 trees, learning rate 0.08, using 17 features: 12 demand lags (1 hour of history), cyclical hour harmonics (sin/cos), and calendar day factor. Achieves 3.26% test MAPE and 6.06 vCPU RMSE.
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
          <h3 className="text-sm font-semibold text-slate-900">
            6. Optimization Approach
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Target capacity is sized as D_t = &lceil;d̂_(t+L) + &delta;&rceil;. Base load is assigned to Basic/Reserved tier (25th percentile), excess capacity up to 40% is assigned to Low-Cost/Spot tier (70% discount), and remaining buffer is On-Demand.
          </p>
        </div>
      </div>

      {/* 7. Collapsible Mathematical Equations */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-3">
        <button
          onClick={() => setShowEquations(!showEquations)}
          className="w-full flex items-center justify-between text-left"
        >
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              Mathematical Formulation & Equations
            </h3>
            <p className="text-xs text-slate-500">
              Formal capacity sizing, safety margin quantile, and tier pricing formulas.
            </p>
          </div>
          <span className="p-1 rounded-md text-slate-500 hover:text-slate-800">
            {showEquations ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
          </span>
        </button>

        {showEquations && (
          <div className="pt-3 border-t border-slate-100 text-xs font-mono space-y-2.5 text-slate-700 animate-in fade-in duration-150">
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-indigo-600 font-semibold block text-[11px]">1. Target Capacity Sizing:</span>
              <p className="mt-1">D_t = ⌈ d̂_(t+L) + δ ⌉,  where L = 2 steps (10-minute actuator delay)</p>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-indigo-600 font-semibold block text-[11px]">2. Safety Margin Quantile:</span>
              <p className="mt-1">δ = Quantile(Validation Residuals, q = 0.999) ≈ +18.2 vCPU</p>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-indigo-600 font-semibold block text-[11px]">3. 3-Tier Capacity Split:</span>
              <p className="mt-1">Basic (Reserved): R = Percentile_25(Training Demand)</p>
              <p className="mt-0.5">Low-Cost (Spot): S_t = ⌊ 0.40 × max(D_t - R, 0) ⌋</p>
              <p className="mt-0.5">Extra (On-Demand): O_t = max(D_t - R, 0) - S_t</p>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-indigo-600 font-semibold block text-[11px]">4. Ready Capacity & Eviction Model:</span>
              <p className="mt-1">K_t = R + O_(t-L) + S_(t-L) - I_t,  where I_t ~ Binomial(S_t, ρ = 0.004)</p>
            </div>
          </div>
        )}
      </div>

      {/* 8. Experimental Results & Evaluation Metrics */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-100 gap-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              8. Experimental Results (Benchmark Comparison)
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Empirical evaluation on real Azure Functions telemetry and synthetic stress workload from paper Section V.
            </p>
          </div>

          <div className="inline-flex rounded-lg bg-slate-100 p-0.5 text-xs font-medium">
            <button
              onClick={() => setActiveTable('table_i')}
              className={`px-3 py-1 rounded-md transition ${
                activeTable === 'table_i' ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Table I: Real Trace
            </button>
            <button
              onClick={() => setActiveTable('table_ii')}
              className={`px-3 py-1 rounded-md transition ${
                activeTable === 'table_ii' ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Table II: Stress Workload
            </button>
            <button
              onClick={() => setActiveTable('table_sensitivity')}
              className={`px-3 py-1 rounded-md transition ${
                activeTable === 'table_sensitivity' ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Table III: Sensitivity (q)
            </button>
          </div>
        </div>

        {/* Table I: Real-Trace Comparison */}
        {activeTable === 'table_i' && (
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 font-semibold uppercase text-[11px] border-b border-slate-200">
                <tr>
                  <th className="py-2.5 px-3.5">Policy</th>
                  <th className="py-2.5 px-3.5">Cost (USD)</th>
                  <th className="py-2.5 px-3.5">Savings vs Static</th>
                  <th className="py-2.5 px-3.5">SLA Viol. (%)</th>
                  <th className="py-2.5 px-3.5">Unmet Demand (%)</th>
                  <th className="py-2.5 px-3.5">Utilization (%)</th>
                  <th className="py-2.5 px-3.5">Scaling Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {tableI.map((r, i) => {
                  const isProposed = r.policy.includes("Proposed (ML+Opt)");
                  return (
                    <tr key={i} className={`hover:bg-slate-50 transition ${isProposed ? 'bg-indigo-50/50 font-semibold text-slate-900' : ''}`}>
                      <td className="py-2.5 px-3.5 flex items-center gap-1.5">
                        {isProposed && <CheckCircle2 className="w-4 h-4 text-indigo-600 shrink-0" />}
                        <span>{r.policy}</span>
                      </td>
                      <td className="py-2.5 px-3.5 font-mono">${r.cost_usd.toFixed(1)}</td>
                      <td className="py-2.5 px-3.5 text-emerald-600 font-medium">
                        {r.policy === "Static-Peak" ? "Baseline" : 
                         r.policy === "Reactive-HPA (60%)" ? "-8.5%" :
                         `${((1441.4 - r.cost_usd) / 1441.4 * 100).toFixed(1)}%`}
                      </td>
                      <td className="py-2.5 px-3.5">
                        <span className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${
                          r.sla_viol_pct <= 0.55 ? "text-emerald-700 bg-emerald-50" : "text-rose-700 bg-rose-50"
                        }`}>
                          {r.sla_viol_pct.toFixed(2)}%
                        </span>
                      </td>
                      <td className="py-2.5 px-3.5 font-mono text-slate-600">{r.unmet_demand_pct ? `${r.unmet_demand_pct.toFixed(3)}%` : '—'}</td>
                      <td className="py-2.5 px-3.5 font-medium">{r.utilization_pct?.toFixed(1)}%</td>
                      <td className="py-2.5 px-3.5 text-slate-500 font-mono">{r.scaling_actions}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Table II: Synthetic Stress Workload (Mean ± SD across 5 seeds) */}
        {activeTable === 'table_ii' && (
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 font-semibold uppercase text-[11px] border-b border-slate-200">
                <tr>
                  <th className="py-2.5 px-3.5">Policy</th>
                  <th className="py-2.5 px-3.5">Cost (USD) [Mean ± SD]</th>
                  <th className="py-2.5 px-3.5">Savings vs Static</th>
                  <th className="py-2.5 px-3.5">SLA Viol. (%) [Mean ± SD]</th>
                  <th className="py-2.5 px-3.5">Policy Role</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {tableII.map((r, i) => {
                  const isProposed = r.policy.includes("Proposed (ML+Opt)");
                  return (
                    <tr key={i} className={`hover:bg-slate-50 transition ${isProposed ? 'bg-indigo-50/50 font-semibold text-slate-900' : ''}`}>
                      <td className="py-2.5 px-3.5 flex items-center gap-1.5">
                        {isProposed && <CheckCircle2 className="w-4 h-4 text-indigo-600 shrink-0" />}
                        <span>{r.policy}</span>
                      </td>
                      <td className="py-2.5 px-3.5 font-mono">
                        ${r.cost_usd.toFixed(1)} {r.cost_sd !== undefined && <span className="text-slate-400">± {r.cost_sd.toFixed(1)}</span>}
                      </td>
                      <td className="py-2.5 px-3.5 text-emerald-600 font-medium">
                        {r.policy === "Static-Peak" ? "Baseline" : `${r.savings_vs_static_pct.toFixed(1)}%`}
                      </td>
                      <td className="py-2.5 px-3.5">
                        <span className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${
                          r.sla_viol_pct <= 1.8 ? "text-emerald-700 bg-emerald-50" : "text-amber-700 bg-amber-50"
                        }`}>
                          {r.sla_viol_pct.toFixed(2)}% {r.sla_viol_sd !== undefined && <span className="text-slate-400 font-normal">± {r.sla_viol_sd.toFixed(2)}%</span>}
                        </span>
                      </td>
                      <td className="py-2.5 px-3.5 text-slate-500 text-[11px]">{r.description || '—'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Table III: Margin Sensitivity Analysis */}
        {activeTable === 'table_sensitivity' && (
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 font-semibold uppercase text-[11px] border-b border-slate-200">
                <tr>
                  <th className="py-2.5 px-3.5">Quantile (q)</th>
                  <th className="py-2.5 px-3.5">Test Cost (USD)</th>
                  <th className="py-2.5 px-3.5">SLA Viol. (%)</th>
                  <th className="py-2.5 px-3.5">Status & Trade-off Assessment</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {marginSensitivity.map((r, i) => {
                  const isSelected = r.q === 0.999;
                  return (
                    <tr key={i} className={`hover:bg-slate-50 transition ${isSelected ? 'bg-indigo-50/50 font-semibold text-slate-900' : ''}`}>
                      <td className="py-2.5 px-3.5 flex items-center gap-1.5 font-mono">
                        {isSelected && <CheckCircle2 className="w-4 h-4 text-indigo-600 shrink-0" />}
                        <span>q = {r.q.toFixed(3)}</span>
                      </td>
                      <td className="py-2.5 px-3.5 font-mono">${r.cost_usd.toFixed(1)}</td>
                      <td className="py-2.5 px-3.5">
                        <span className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${
                          r.sla_viol_pct <= 1.0 ? "text-emerald-700 bg-emerald-50" : "text-rose-700 bg-rose-50"
                        }`}>
                          {r.sla_viol_pct.toFixed(2)}%
                        </span>
                      </td>
                      <td className="py-2.5 px-3.5 text-slate-600 text-[11px]">{r.description}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Dynamic Key Findings Callout matching Paper Section V */}
        <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200/80 text-xs text-slate-600 space-y-1">
          {activeTable === 'table_i' && (
            <>
              <p>&bull; <strong>40.2% Cost Savings:</strong> Cuts weekly spend from $1,173.8 (Reactive-HPA 80%) and $1,564.0 (HPA 60%) to <strong>$701.8 USD</strong>.</p>
              <p>&bull; <strong>51.3% Savings vs Static:</strong> Outperforms static over-provisioning ($1,441.4 USD) with zero manual capacity guessing.</p>
              <p>&bull; <strong>70% SLA Violation Cut:</strong> Proactive lookahead reduces SLA violations from 1.71% (no forecast) down to <strong>0.51%</strong>.</p>
              <p>&bull; <strong>Highest Utilization:</strong> Reaches <strong>87.6%</strong> average CPU utilization with 1,744 scaling actions (fewer actuator oscillations).</p>
            </>
          )}

          {activeTable === 'table_ii' && (
            <>
              <p>&bull; <strong>34.5% Cost Reduction:</strong> Saves $1,918.6 ± 296.6 vs $2,928.9 ± 13.1 USD compared to Reactive-HPA 60% on bursty workload.</p>
              <p>&bull; <strong>65.3% Cost Savings:</strong> Compared to Static-Peak provisioning ($5,522.3 ± 204.8 USD across 5 seeds).</p>
              <p>&bull; <strong>SLA Reliability:</strong> Mean violation rate of 1.72% ± 1.47% is statistically indistinguishable from Reactive-HPA (2.01% ± 0.26%).</p>
              <p>&bull; <strong>Core Finding:</strong> Capacity allocation strategy (3-tier mix) provides the primary financial savings even during unpredictable bursts.</p>
            </>
          )}

          {activeTable === 'table_sensitivity' && (
            <>
              <p>&bull; <strong>Validation Criterion:</strong> Quantile <strong>q = 0.999</strong> selected on 20% validation data to keep SLA violations under 1.0%.</p>
              <p>&bull; <strong>Empirical Test Performance:</strong> Produces exactly 0.51% violations at $701.8 USD on the completely unseen holdout week.</p>
              <p>&bull; <strong>Cost/Reliability Trade-off:</strong> Relaxing q to 0.950 lowers cost slightly ($646.8) but drives violations to 8.42%.</p>
            </>
          )}
        </div>
      </div>

      {/* 9. Limitations and Future Improvements */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-2">
        <h3 className="text-sm font-semibold text-slate-900">
          9. Limitations and Future Scope
        </h3>
        <p className="text-xs text-slate-600 leading-relaxed">
          Current evaluation assumes single-region pricing and fixed 5-minute discrete steps. Future enhancements include multi-region spot price arbitrage, reinforcement-learning based dynamic safety margin adaptation, and container-level cold-start optimization for serverless function runtimes.
        </p>
      </div>
    </div>
  );
}
