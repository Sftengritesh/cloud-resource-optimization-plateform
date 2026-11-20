import React, { useState, useEffect } from 'react';
import { 
  SlidersHorizontal, 
  Sparkles, 
  ChevronDown, 
  ChevronUp 
} from 'lucide-react';
import api from '../services/api';
import BeforeAfterComparison from '../components/BeforeAfterComparison';

export default function ResourceOptimizer({ showToast }) {
  const [loading, setLoading] = useState(false);
  const [catalog, setCatalog] = useState([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  
  const [inputs, setInputs] = useState({
    cpu_utilization: 85.0,
    memory_utilization: 78.0,
    network_usage: 220.0,
    request_count: 21600,
    active_users: 2160,
    current_instances: 8,
    current_instance_type: 'c5.xlarge',
    safety_margin: 0.15,
    force_homogeneous: false
  });

  const [optResult, setOptResult] = useState(null);

  useEffect(() => {
    fetchCatalog();
    handleOptimize();
  }, []);

  const fetchCatalog = async () => {
    try {
      const res = await api.getResources();
      setCatalog(res.instances || []);
    } catch (e) {
      console.error(e);
    }
  };

  const handleOptimize = async (e) => {
    if (e) e.preventDefault();
    try {
      setLoading(true);
      const res = await api.optimizeResources(inputs);
      setOptResult(res.optimization);
      if (e && showToast) {
        showToast('Resource optimization calculated successfully.', 'success');
      }
    } catch (err) {
      if (showToast) showToast('Failed to optimize resources', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Resource Optimizer
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Allocate cloud resources efficiently across cost tiers while controlling costs and maintaining reliability.
        </p>
      </div>

      {/* Configuration Card */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-5">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              Current Resource Configuration
            </h3>
            <p className="text-xs text-slate-500">
              Set your current fleet parameters to calculate optimal right-sizing.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="text-xs font-medium text-slate-600 hover:text-slate-900 inline-flex items-center gap-1"
          >
            {showAdvanced ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            <span>{showAdvanced ? 'Simple Mode' : 'Workload Details'}</span>
          </button>
        </div>

        <form onSubmit={handleOptimize} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1.5">
                Current Instances
              </label>
              <input
                type="number"
                min="1"
                max="50"
                value={inputs.current_instances}
                onChange={(e) => setInputs({ ...inputs, current_instances: parseInt(e.target.value) || 1 })}
                className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1.5">
                Instance Type
              </label>
              <select
                value={inputs.current_instance_type}
                onChange={(e) => setInputs({ ...inputs, current_instance_type: e.target.value })}
                className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
              >
                <option value="c5.xlarge">c5.xlarge (4 vCPU, 8 GiB RAM)</option>
                <option value="c5.large">c5.large (2 vCPU, 4 GiB RAM)</option>
                <option value="c5.2xlarge">c5.2xlarge (8 vCPU, 16 GiB RAM)</option>
              </select>
            </div>

            <div>
              <div className="flex justify-between items-center mb-1.5">
                <label className="text-xs font-medium text-slate-600">
                  Safety Headroom
                </label>
                <span className="text-xs font-semibold text-indigo-600">
                  {Math.round(inputs.safety_margin * 100)}%
                </span>
              </div>
              <input
                type="range"
                min="0.05"
                max="0.40"
                step="0.05"
                value={inputs.safety_margin}
                onChange={(e) => setInputs({ ...inputs, safety_margin: parseFloat(e.target.value) })}
                className="w-full accent-indigo-600 mt-2"
              />
            </div>
          </div>

          {/* Advanced Workload Inputs (Collapsible) */}
          {showAdvanced && (
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 pt-3 border-t border-slate-100 animate-in fade-in duration-150">
              <div>
                <label className="block text-[11px] font-medium text-slate-500 mb-1">CPU Usage (%)</label>
                <input
                  type="number"
                  step="0.5"
                  value={inputs.cpu_utilization}
                  onChange={(e) => setInputs({ ...inputs, cpu_utilization: parseFloat(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800"
                />
              </div>
              <div>
                <label className="block text-[11px] font-medium text-slate-500 mb-1">Memory (%)</label>
                <input
                  type="number"
                  step="0.5"
                  value={inputs.memory_utilization}
                  onChange={(e) => setInputs({ ...inputs, memory_utilization: parseFloat(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800"
                />
              </div>
              <div>
                <label className="block text-[11px] font-medium text-slate-500 mb-1">Network (MB/s)</label>
                <input
                  type="number"
                  value={inputs.network_usage}
                  onChange={(e) => setInputs({ ...inputs, network_usage: parseFloat(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800"
                />
              </div>
              <div>
                <label className="block text-[11px] font-medium text-slate-500 mb-1">Invocations</label>
                <input
                  type="number"
                  value={inputs.request_count}
                  onChange={(e) => setInputs({ ...inputs, request_count: parseInt(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800"
                />
              </div>
              <div>
                <label className="block text-[11px] font-medium text-slate-500 mb-1">Active Users</label>
                <input
                  type="number"
                  value={inputs.active_users}
                  onChange={(e) => setInputs({ ...inputs, active_users: parseInt(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800"
                />
              </div>
            </div>
          )}

          <div className="flex items-center justify-between pt-2">
            <span className="text-xs text-slate-500">
              Calculates capacity across Basic, Low-Cost, and Extra resource tiers.
            </span>
            <button
              type="submit"
              disabled={loading}
              className="btn-primary"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Calculating...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Run Optimization</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* Before and After Comparison Result */}
      {optResult && (
        <BeforeAfterComparison data={optResult} />
      )}
    </div>
  );
}
