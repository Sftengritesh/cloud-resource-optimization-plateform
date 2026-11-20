import React, { useState, useEffect } from 'react';
import { 
  Sparkles, 
  Terminal, 
  ShieldCheck
} from 'lucide-react';
import api from '../services/api';

export default function Recommendations({ showToast }) {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRecs();
  }, []);

  const fetchRecs = async () => {
    try {
      setLoading(true);
      const res = await api.getRecommendations();
      setRecommendations(res.recommendations || []);
    } catch (e) {
      if (showToast) showToast('Failed to load suggestions', 'error');
    } finally {
      setLoading(false);
    }
  };

  const getPriorityBadge = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'high':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'medium':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      default:
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          AI Suggestions
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Practical optimization suggestions to right-size capacity, adopt lower-cost tiers, and control spending.
        </p>
      </div>

      {/* Recommendations List */}
      <div className="space-y-4">
        {loading ? (
          <div className="bg-white border border-slate-200 rounded-xl p-12 text-center text-slate-400 text-sm">
            Evaluating cloud resources and generating suggestions...
          </div>
        ) : recommendations.length === 0 ? (
          <div className="bg-white border border-slate-200 rounded-xl p-12 text-center text-slate-500 text-sm">
            No optimization suggestions found for current cluster state.
          </div>
        ) : (
          recommendations.map((rec) => (
            <div
              key={rec.id}
              className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4 hover:border-slate-300 transition"
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-100">
                <div className="flex items-center gap-2.5">
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-600 font-mono">
                    {rec.id}
                  </span>
                  <h3 className="text-sm font-semibold text-slate-900">
                    {rec.title}
                  </h3>
                </div>

                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border self-start sm:self-center ${getPriorityBadge(rec.severity)}`}>
                  {rec.severity} Priority
                </span>
              </div>

              <p className="text-sm text-slate-600 leading-relaxed">
                {rec.summary}
              </p>

              {/* Impact & Action Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1 text-xs">
                <div className="p-3 rounded-lg bg-emerald-50/50 border border-emerald-100/80">
                  <span className="text-[11px] font-semibold text-emerald-800 uppercase tracking-wide block">
                    Estimated Cost Impact
                  </span>
                  <p className="mt-1 font-medium text-emerald-700 text-sm">
                    {rec.impact}
                  </p>
                </div>

                <div className="p-3 rounded-lg bg-indigo-50/50 border border-indigo-100/80">
                  <span className="text-[11px] font-semibold text-indigo-800 uppercase tracking-wide block">
                    Recommended Action
                  </span>
                  <p className="mt-1 font-medium text-indigo-700 text-sm">
                    {rec.action}
                  </p>
                </div>
              </div>

              {/* Reliability Trade-off note if available */}
              <div className="flex items-center gap-2 text-xs text-slate-500 pt-1">
                <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0" />
                <span>
                  <strong>Reliability Guardrail:</strong> 40% cap on low-cost spot capacity ensures fault-tolerance even if unexpected evictions occur.
                </span>
              </div>

              {/* CLI Command */}
              {rec.cli_command && (
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs font-mono text-slate-700 flex items-center justify-between gap-3 overflow-x-auto">
                  <div className="flex items-center gap-2">
                    <Terminal className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                    <span>{rec.cli_command}</span>
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
