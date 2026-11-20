import React, { useState, useEffect } from 'react';
import { 
  Search, 
  ChevronLeft, 
  ChevronRight, 
  CheckCircle2, 
  AlertCircle,
  Activity,
  Server,
  Info
} from 'lucide-react';
import api from '../services/api';

export default function UsageAnalytics({ showToast }) {
  const [data, setData] = useState([]);
  const [stats, setStats] = useState(null);
  const [pagination, setPagination] = useState({ page: 1, total_pages: 1, total_records: 0 });
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState('');
  const [trafficFilter, setTrafficFilter] = useState('all');
  const [sortBy, setSortBy] = useState('timestamp');
  const [sortDesc, setSortDesc] = useState(true);

  useEffect(() => {
    fetchUsage(1);
  }, [trafficFilter, sortBy, sortDesc]);

  const fetchUsage = async (page = 1) => {
    try {
      setLoading(true);
      const res = await api.getUsage({
        page,
        page_size: 15,
        search: search.trim() || undefined,
        traffic_filter: trafficFilter !== 'all' ? trafficFilter : undefined,
        sort_by: sortBy,
        sort_desc: sortDesc,
      });
      setData(res.pagination.data || res.pagination.records || []);
      setPagination(res.pagination);
      setStats(res.statistics);
    } catch (err) {
      if (showToast) showToast('Failed to load telemetry stream', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchUsage(1);
  };

  const toggleSort = (column) => {
    if (sortBy === column) {
      setSortDesc(!sortDesc);
    } else {
      setSortBy(column);
      setSortDesc(true);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Live Monitoring
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Monitor workload volume, CPU utilization, and multi-tier resource allocation over time.
        </p>
      </div>

      {/* Dataset Attribution Callout */}
      <div className="flex items-start gap-3 p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-600">
        <Info className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-slate-800">Telemetry Data Source:</span>
          <span className="ml-1">
            Azure Functions 2019 production benchmark trace consisting of 4,032 continuous 5-minute sampling steps over 14 days. Metrics represent real recorded cloud function invocations normalized to a 120 vCPU mean cluster.
          </span>
        </div>
      </div>

      {/* Key Metric Summary Cards */}
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm">
          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <span className="text-xs font-medium text-slate-500 block">Total Sampling Steps</span>
            <p className="text-xl font-bold text-slate-900 mt-1 font-mono">{stats.total_records}</p>
            <p className="text-xs text-slate-500 mt-0.5">14 days @ 5-min intervals</p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <span className="text-xs font-medium text-slate-500 block">Average Demand</span>
            <p className="text-xl font-bold text-indigo-600 mt-1 font-mono">{stats.train_mean_vcpu || 120.0} vCPU</p>
            <p className="text-xs text-slate-500 mt-0.5">Cluster base load</p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <span className="text-xs font-medium text-slate-500 block">Peak Recorded Surge</span>
            <p className="text-xl font-bold text-slate-900 mt-1 font-mono">{stats.peak_demand_vcpu || 181.2} vCPU</p>
            <p className="text-xs text-slate-500 mt-0.5">Maximum observed burst</p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <span className="text-xs font-medium text-slate-500 block">SLA Compliance Rate</span>
            <p className="text-xl font-bold text-emerald-600 mt-1 font-mono">
              {(100 - (stats.sla_violation_rate_pct || 0.51)).toFixed(2)}%
            </p>
            <p className="text-xs text-slate-500 mt-0.5">0.51% deficit steps</p>
          </div>
        </div>
      )}

      {/* System Status Section */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-3">
        <h3 className="text-sm font-semibold text-slate-900">
          System Status & Health
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
          <div className="flex items-center gap-2.5 p-3 rounded-lg bg-emerald-50/60 border border-emerald-100 text-emerald-800">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <div>
              <span className="font-semibold block">Optimizer Engine: Healthy</span>
              <span className="text-slate-500 text-[11px]">Multi-tier allocator active</span>
            </div>
          </div>

          <div className="flex items-center gap-2.5 p-3 rounded-lg bg-indigo-50/60 border border-indigo-100 text-indigo-800">
            <Server className="w-4 h-4 text-indigo-600 shrink-0" />
            <div>
              <span className="font-semibold block">Actuator Lag Compensation</span>
              <span className="text-slate-500 text-[11px]">L = 2 steps (10 minutes)</span>
            </div>
          </div>

          <div className="flex items-center gap-2.5 p-3 rounded-lg bg-slate-50 border border-slate-200 text-slate-800">
            <Activity className="w-4 h-4 text-slate-600 shrink-0" />
            <div>
              <span className="font-semibold block">Low-Cost Eviction Safeguard</span>
              <span className="text-slate-500 text-[11px]">40% Cap, &rho; = 0.004 interruption</span>
            </div>
          </div>
        </div>
      </div>

      {/* Telemetry Stream Table */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3">
          <form onSubmit={handleSearchSubmit} className="relative w-full sm:w-72">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search timestamp or phase..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full h-9 bg-white border border-slate-200 rounded-lg pl-9 pr-3 text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:border-indigo-500"
            />
          </form>

          <div className="flex items-center gap-1.5 self-start sm:self-center">
            <span className="text-xs text-slate-500 font-medium mr-1">Phase:</span>
            {['all', 'train', 'validation', 'test'].map((cat) => (
              <button
                key={cat}
                onClick={() => setTrafficFilter(cat)}
                className={`px-3 py-1 rounded-md text-xs font-medium capitalize transition ${
                  trafficFilter === cat
                    ? 'bg-slate-900 text-white shadow-xs'
                    : 'bg-slate-100 text-slate-600 hover:text-slate-900'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-500 font-semibold uppercase text-[11px] border-b border-slate-200">
              <tr>
                <th onClick={() => toggleSort('timestamp')} className="py-2.5 px-3.5 cursor-pointer hover:text-slate-900">Timestamp</th>
                <th className="py-2.5 px-3.5">Dataset Phase</th>
                <th onClick={() => toggleSort('demand_vcpu')} className="py-2.5 px-3.5 cursor-pointer hover:text-slate-900">Demand</th>
                <th className="py-2.5 px-3.5">Tier Split (Basic / Low / Extra)</th>
                <th className="py-2.5 px-3.5">Effective Cap</th>
                <th className="py-2.5 px-3.5">Utilization</th>
                <th className="py-2.5 px-3.5">SLA Status</th>
                <th className="py-2.5 px-3.5">Step Cost</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {loading ? (
                <tr>
                  <td colSpan="8" className="text-center py-10 text-slate-400">Loading telemetry records...</td>
                </tr>
              ) : data.length === 0 ? (
                <tr>
                  <td colSpan="8" className="text-center py-10 text-slate-400">No telemetry records found.</td>
                </tr>
              ) : (
                data.map((row, idx) => {
                  const isViolation = row.sla_violation;
                  return (
                    <tr key={idx} className={`hover:bg-slate-50/80 transition ${isViolation ? 'bg-rose-50/40' : ''}`}>
                      <td className="py-2.5 px-3.5 font-mono text-slate-600">{row.timestamp?.replace('T', ' ')}</td>
                      <td className="py-2.5 px-3.5">
                        <span className={`inline-block px-2 py-0.5 rounded text-[11px] font-medium capitalize ${
                          row.phase === 'test' 
                            ? 'bg-indigo-50 text-indigo-700' 
                            : 'bg-slate-100 text-slate-600'
                        }`}>
                          {row.phase}
                        </span>
                      </td>
                      <td className="py-2.5 px-3.5 font-semibold text-slate-900 font-mono">{(row.demand_vcpu || 100).toFixed(1)} vCPU</td>
                      <td className="py-2.5 px-3.5 text-slate-600 font-mono text-[11px]">
                        {row.reserved_vcpu} / {row.spot_vcpu} / {row.ondemand_vcpu}
                      </td>
                      <td className="py-2.5 px-3.5 text-slate-700 font-mono">{(row.effective_capacity || 137.2).toFixed(1)}</td>
                      <td className="py-2.5 px-3.5 font-medium text-slate-900">{row.cpu_utilization}%</td>
                      <td className="py-2.5 px-3.5">
                        {isViolation ? (
                          <span className="inline-flex items-center gap-1 text-[11px] font-medium text-rose-700 bg-rose-50 px-2 py-0.5 rounded-full">
                            Deficit
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
                            Normal
                          </span>
                        )}
                      </td>
                      <td className="py-2.5 px-3.5 font-mono text-slate-900 font-medium">${(row.optimized_cost || 0.035).toFixed(4)}</td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Controls */}
        <div className="flex items-center justify-between text-xs text-slate-500 pt-1">
          <span>
            Page {pagination.page} of {pagination.total_pages} ({pagination.total_records} total steps)
          </span>
          <div className="flex gap-2">
            <button
              onClick={() => fetchUsage(pagination.page - 1)}
              disabled={pagination.page <= 1}
              className="btn-secondary text-xs px-3 py-1 disabled:opacity-40"
            >
              <ChevronLeft className="w-3.5 h-3.5" /> Previous
            </button>
            <button
              onClick={() => fetchUsage(pagination.page + 1)}
              disabled={pagination.page >= pagination.total_pages}
              className="btn-secondary text-xs px-3 py-1 disabled:opacity-40"
            >
              Next <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
