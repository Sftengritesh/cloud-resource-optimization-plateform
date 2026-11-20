import React, { useState } from 'react';
import { 
  ResponsiveContainer, 
  AreaChart, 
  Area, 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend 
} from 'recharts';

export default function OptimizationChart({ timeSeries = [] }) {
  const [activeView, setActiveView] = useState('cost'); // 'cost', 'allocation', 'utilization'
  const [timeRange, setTimeRange] = useState('3h');

  const sliceCount = timeRange === '1h' ? 12 : (timeRange === '3h' ? 36 : (timeRange === '12h' ? 144 : 60));
  const data = (timeSeries || []).slice(-sliceCount);

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white border border-slate-200 p-3 rounded-lg shadow-md text-xs space-y-1">
          <p className="font-semibold text-slate-700 pb-1 border-b border-slate-100">{label}</p>
          {payload.map((item, idx) => (
            <div key={idx} className="flex items-center justify-between gap-4 py-0.5" style={{ color: item.color }}>
              <span className="text-slate-600">{item.name}:</span>
              <span className="font-semibold font-mono">{item.value}</span>
            </div>
          ))}
        </div>
      );
    }
    return null;
  };

  if (!timeSeries || timeSeries.length === 0) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-8 text-center text-slate-500 text-sm">
        No telemetry time series data available.
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
      {/* Chart Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 gap-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">
            {activeView === 'cost' && 'Cost Comparison (Hourly Spend)'}
            {activeView === 'allocation' && 'Resource Allocation by Tier'}
            {activeView === 'utilization' && 'CPU Utilization Trend'}
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            5-minute sampling intervals &bull; Real Azure Functions workload trace
          </p>
        </div>

        {/* View Switchers */}
        <div className="flex flex-wrap items-center gap-2">
          {/* Time Filter */}
          <div className="inline-flex rounded-lg bg-slate-100 p-0.5 text-xs font-medium text-slate-600">
            {['1h', '3h', '12h'].map((r) => (
              <button
                key={r}
                onClick={() => setTimeRange(r)}
                className={`px-2.5 py-1 rounded-md transition ${
                  timeRange === r ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'hover:text-slate-900'
                }`}
              >
                {r}
              </button>
            ))}
          </div>

          {/* Metric Filter */}
          <div className="inline-flex rounded-lg bg-slate-100 p-0.5 text-xs font-medium text-slate-600">
            <button
              onClick={() => setActiveView('cost')}
              className={`px-3 py-1 rounded-md transition ${
                activeView === 'cost' ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'hover:text-slate-900'
              }`}
            >
              Cost
            </button>
            <button
              onClick={() => setActiveView('allocation')}
              className={`px-3 py-1 rounded-md transition ${
                activeView === 'allocation' ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'hover:text-slate-900'
              }`}
            >
              Resources
            </button>
            <button
              onClick={() => setActiveView('utilization')}
              className={`px-3 py-1 rounded-md transition ${
                activeView === 'utilization' ? 'bg-white text-slate-900 shadow-xs font-semibold' : 'hover:text-slate-900'
              }`}
            >
              Utilization
            </button>
          </div>
        </div>
      </div>

      {/* Chart Canvas */}
      <div className="h-72 mt-5">
        <ResponsiveContainer width="100%" height="100%">
          {activeView === 'cost' ? (
            <AreaChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="optCostGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#4F46E5" stopOpacity={0.15}/>
                  <stop offset="95%" stopColor="#4F46E5" stopOpacity={0.0}/>
                </linearGradient>
                <linearGradient id="currCostGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#94A3B8" stopOpacity={0.15}/>
                  <stop offset="95%" stopColor="#94A3B8" stopOpacity={0.0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
              <XAxis dataKey="hour" stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} />
              <YAxis stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} unit=" $" />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
              <Area 
                type="monotone" 
                dataKey="current_cost" 
                name="Current Cost ($/hr)" 
                stroke="#94A3B8" 
                strokeWidth={2}
                fillOpacity={1} 
                fill="url(#currCostGrad)" 
              />
              <Area 
                type="monotone" 
                dataKey="optimized_cost" 
                name="Optimized Cost ($/hr)" 
                stroke="#4F46E5" 
                strokeWidth={2}
                fillOpacity={1} 
                fill="url(#optCostGrad)" 
              />
            </AreaChart>
          ) : activeView === 'allocation' ? (
            <AreaChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="tierResGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#4F46E5" stopOpacity={0.4}/>
                  <stop offset="95%" stopColor="#4F46E5" stopOpacity={0.05}/>
                </linearGradient>
                <linearGradient id="tierSpotGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10B981" stopOpacity={0.4}/>
                  <stop offset="95%" stopColor="#10B981" stopOpacity={0.05}/>
                </linearGradient>
                <linearGradient id="tierOdGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#0EA5E9" stopOpacity={0.4}/>
                  <stop offset="95%" stopColor="#0EA5E9" stopOpacity={0.05}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
              <XAxis dataKey="hour" stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} />
              <YAxis stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} unit=" vCPU" />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
              <Area 
                type="monotone" 
                dataKey="reserved_vcpu" 
                stackId="1"
                name="Basic Resources (Reserved)" 
                stroke="#4F46E5" 
                fillOpacity={1} 
                fill="url(#tierResGrad)" 
              />
              <Area 
                type="monotone" 
                dataKey="spot_vcpu" 
                stackId="1"
                name="Low-Cost Resources (Spot)" 
                stroke="#10B981" 
                fillOpacity={1} 
                fill="url(#tierSpotGrad)" 
              />
              <Area 
                type="monotone" 
                dataKey="ondemand_vcpu" 
                stackId="1"
                name="Extra Resources (On-Demand)" 
                stroke="#0EA5E9" 
                fillOpacity={1} 
                fill="url(#tierOdGrad)" 
              />
              <Line 
                type="monotone" 
                dataKey="demand_vcpu" 
                name="Actual Workload Demand" 
                stroke="#0F172A" 
                strokeWidth={2} 
                dot={false}
              />
            </AreaChart>
          ) : (
            <AreaChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="utilGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10B981" stopOpacity={0.25}/>
                  <stop offset="95%" stopColor="#10B981" stopOpacity={0.0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
              <XAxis dataKey="hour" stroke="#94a3b8" tick={{ fontSize: 11 }} tickLine={false} />
              <YAxis stroke="#94a3b8" domain={[0, 100]} tick={{ fontSize: 11 }} tickLine={false} unit="%" />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
              <Area 
                type="monotone" 
                dataKey="cpu_utilization" 
                name="Resource Utilization (%)" 
                stroke="#10B981" 
                strokeWidth={2}
                fillOpacity={1} 
                fill="url(#utilGrad)" 
              />
            </AreaChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
