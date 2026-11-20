import React from 'react';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';

export default function MetricCard({ 
  label, 
  value, 
  description, 
  trend, 
  trendDirection = 'positive' // 'positive' (good), 'negative' (bad), or 'neutral'
}) {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm transition hover:border-slate-300">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500 tracking-wide">
          {label}
        </span>
        {trend && (
          <span className={`inline-flex items-center gap-0.5 text-xs font-medium px-2 py-0.5 rounded-full ${
            trendDirection === 'positive' 
              ? 'text-emerald-700 bg-emerald-50' 
              : trendDirection === 'negative'
              ? 'text-rose-700 bg-rose-50'
              : 'text-slate-600 bg-slate-100'
          }`}>
            {trendDirection === 'positive' ? (
              <ArrowDownRight className="w-3.5 h-3.5" />
            ) : trendDirection === 'negative' ? (
              <ArrowUpRight className="w-3.5 h-3.5" />
            ) : null}
            {trend}
          </span>
        )}
      </div>

      <div className="mt-3">
        <div className="text-2xl font-bold text-slate-900 tracking-tight">
          {value}
        </div>
        {description && (
          <p className="mt-1 text-xs text-slate-500 leading-normal">
            {description}
          </p>
        )}
      </div>
    </div>
  );
}
