import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, 
  Send 
} from 'lucide-react';
import { 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend 
} from 'recharts';
import api from '../services/api';

export default function WorkloadPrediction({ showToast }) {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [predicting, setPredicting] = useState(false);

  const [formData, setFormData] = useState({
    cpu_utilization: 85.0,
    memory_utilization: 78.0,
    network_usage: 220.0,
    request_count: 21600,
    active_users: 2160
  });

  const [predictionResult, setPredictionResult] = useState(null);

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    try {
      setLoading(true);
      const res = await api.getMLMetrics();
      setMetrics(res.metrics);
    } catch (err) {
      if (showToast) showToast('Failed to load prediction metrics', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    try {
      setPredicting(true);
      const res = await api.predictWorkload(formData);
      setPredictionResult(res.prediction);
      if (showToast) showToast('Workload forecast computed successfully.', 'success');
    } catch (err) {
      if (showToast) showToast('Failed to predict workload', 'error');
    } finally {
      setPredicting(false);
    }
  };

  const CustomChartTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white border border-slate-200 p-2.5 rounded-lg shadow-md text-xs space-y-1">
          <p className="font-semibold text-slate-700">{label}</p>
          {payload.map((item, idx) => (
            <div key={idx} className="flex justify-between gap-3" style={{ color: item.color }}>
              <span>{item.name}:</span>
              <span className="font-semibold font-mono">{item.value} vCPU</span>
            </div>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Cost Predictor
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Forecast upcoming cloud demand and costs 10 minutes in advance to prevent VM provisioning delays.
        </p>
      </div>

      {/* Explanatory Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm space-y-1.5">
          <span className="text-xs font-semibold text-indigo-600 uppercase tracking-wider block">
            What It Predicts
          </span>
          <p className="font-semibold text-slate-800">Future Workload Demand</p>
          <p className="text-xs text-slate-500">
            Estimates exact CPU and memory needed 10 minutes (2 steps) ahead so instances are ready before traffic spikes arrive.
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm space-y-1.5">
          <span className="text-xs font-semibold text-indigo-600 uppercase tracking-wider block">
            Input Data Used
          </span>
          <p className="font-semibold text-slate-800">17 Historical & Time Features</p>
          <p className="text-xs text-slate-500">
            Uses the last 1 hour of demand trends (12 lags), cyclical time-of-day sin/cos curves, and calendar day patterns.
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm space-y-1.5">
          <span className="text-xs font-semibold text-indigo-600 uppercase tracking-wider block">
            SLA Safety Margin
          </span>
          <p className="font-semibold text-slate-800">Validation Calibrated Buffer</p>
          <p className="text-xs text-slate-500">
            Adds a calibrated buffer (+{metrics?.safety_delta || 18.2} vCPU) to ensure under-prediction errors do not violate SLAs.
          </p>
        </div>
      </div>

      {/* Prediction Calculator & Result */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Input Form */}
        <div className="lg:col-span-6 bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              Generate Forecast
            </h3>
            <p className="text-xs text-slate-500">
              Enter current telemetry values to predict demand and tier sizing 10 minutes ahead.
            </p>
          </div>

          <form onSubmit={handlePredict} className="space-y-4 text-xs">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-slate-600 font-medium mb-1">CPU Usage (%)</label>
                <input
                  type="number"
                  step="0.5"
                  value={formData.cpu_utilization}
                  onChange={(e) => setFormData({ ...formData, cpu_utilization: parseFloat(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
              <div>
                <label className="block text-slate-600 font-medium mb-1">Memory Usage (%)</label>
                <input
                  type="number"
                  step="0.5"
                  value={formData.memory_utilization}
                  onChange={(e) => setFormData({ ...formData, memory_utilization: parseFloat(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-slate-600 font-medium mb-1">Invocations</label>
                <input
                  type="number"
                  value={formData.request_count}
                  onChange={(e) => setFormData({ ...formData, request_count: parseInt(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
              <div>
                <label className="block text-slate-600 font-medium mb-1">Active Users</label>
                <input
                  type="number"
                  value={formData.active_users}
                  onChange={(e) => setFormData({ ...formData, active_users: parseInt(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
              <div>
                <label className="block text-slate-600 font-medium mb-1">Throughput (MB/s)</label>
                <input
                  type="number"
                  step="0.5"
                  value={formData.network_usage}
                  onChange={(e) => setFormData({ ...formData, network_usage: parseFloat(e.target.value) || 0 })}
                  className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={predicting}
              className="btn-primary w-full"
            >
              {predicting ? (
                <>
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Computing Prediction...</span>
                </>
              ) : (
                <>
                  <Send className="w-4 h-4" />
                  <span>Predict Demand & Costs</span>
                </>
              )}
            </button>
          </form>
        </div>

        {/* Prediction Results */}
        <div className="lg:col-span-6 bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-900 pb-3 border-b border-slate-100">
              Predicted Resource Requirement
            </h3>

            {predictionResult ? (
              <div className="mt-4 space-y-4">
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-center">
                  <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
                    <span className="text-xs text-slate-500 block">Raw Predicted Demand</span>
                    <p className="text-lg font-bold text-slate-800 mt-0.5 font-mono">{predictionResult.predicted_cpu} vCPU</p>
                  </div>
                  <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-100">
                    <span className="text-xs text-indigo-600 font-medium block">Target Sized Capacity</span>
                    <p className="text-lg font-bold text-indigo-700 mt-0.5 font-mono">{predictionResult.target_capacity_vcpu} vCPU</p>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
                    <span className="text-xs text-slate-500 block">Forecast Horizon</span>
                    <p className="text-lg font-bold text-slate-800 mt-0.5 font-mono">10 Minutes</p>
                  </div>
                </div>

                <div className="p-3.5 rounded-lg border border-slate-200 space-y-2">
                  <span className="text-xs font-semibold text-slate-600 block uppercase tracking-wide">
                    Allocated Resource Breakdown:
                  </span>
                  <div className="grid grid-cols-3 gap-2 text-center text-xs">
                    <div className="p-2 rounded bg-slate-50">
                      <span className="text-slate-500 block text-[11px]">Basic (Reserved)</span>
                      <span className="font-bold text-slate-900 font-mono">{predictionResult.reserved_vcpu} vCPU</span>
                    </div>
                    <div className="p-2 rounded bg-slate-50">
                      <span className="text-slate-500 block text-[11px]">Low-Cost (Spot)</span>
                      <span className="font-bold text-slate-900 font-mono">{predictionResult.spot_vcpu} vCPU</span>
                    </div>
                    <div className="p-2 rounded bg-slate-50">
                      <span className="text-slate-500 block text-[11px]">Extra (On-Demand)</span>
                      <span className="font-bold text-slate-900 font-mono">{predictionResult.ondemand_vcpu} vCPU</span>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="h-44 flex flex-col items-center justify-center text-slate-400 text-sm">
                Submit the form to generate a 10-minute demand forecast.
              </div>
            )}
          </div>

          <div className="pt-3 border-t border-slate-100 text-xs text-slate-500 flex justify-between items-center">
            <span>Actuator lag compensated: L = 2 steps</span>
            <span className="font-medium text-emerald-600">SLA Violation Risk: &lt;1%</span>
          </div>
        </div>
      </div>

      {/* Historical vs Predicted Chart */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">
            Actual vs Predicted Workload Demand (Test Period)
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Holdout evaluation week on Azure Functions 2019 dataset.
          </p>
        </div>

        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={metrics?.actual_vs_predicted_samples || []} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
              <XAxis dataKey="step" stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} />
              <YAxis stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} unit=" vCPU" />
              <Tooltip content={<CustomChartTooltip />} />
              <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
              <Line type="monotone" dataKey="actual_demand" name="Actual Demand" stroke="#94A3B8" strokeWidth={1.5} dot={false} />
              <Line type="monotone" dataKey="predicted_demand" name="Predicted Demand" stroke="#4F46E5" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="safety_capacity" name="Target Capacity (Buffered)" stroke="#10B981" strokeWidth={1.5} strokeDasharray="3 3" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Secondary Section: Model Performance */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
        <div className="border-b border-slate-100 pb-3">
          <h3 className="text-sm font-semibold text-slate-900">
            Model Performance
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Statistical accuracy and error metrics evaluated on holdout test data.
          </p>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm">
          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-100">
            <span className="text-xs text-slate-500 block font-medium">Algorithm</span>
            <p className="font-semibold text-slate-800 mt-1">Histogram Gradient Boosting</p>
            <p className="text-xs text-slate-500 mt-0.5">200 estimators, lr=0.08</p>
          </div>

          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-100">
            <span className="text-xs text-slate-500 block font-medium">Mean Absolute Percentage Error (MAPE)</span>
            <p className="font-semibold text-emerald-600 mt-1 font-mono text-base">{metrics?.evaluation?.mape || 3.26}%</p>
            <p className="text-xs text-slate-500 mt-0.5">31% improvement vs naive baseline</p>
          </div>

          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-100">
            <span className="text-xs text-slate-500 block font-medium">Root Mean Square Error (RMSE)</span>
            <p className="font-semibold text-slate-800 mt-1 font-mono text-base">{metrics?.evaluation?.rmse || 6.06} vCPU</p>
            <p className="text-xs text-slate-500 mt-0.5">On 120 vCPU mean workload</p>
          </div>

          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-100">
            <span className="text-xs text-slate-500 block font-medium">Safety Residual Margin (&delta;)</span>
            <p className="font-semibold text-indigo-600 mt-1 font-mono text-base">+{metrics?.safety_delta || 18.2} vCPU</p>
            <p className="text-xs text-slate-500 mt-0.5">Calibrated at q = 0.999</p>
          </div>
        </div>
      </div>
    </div>
  );
}
