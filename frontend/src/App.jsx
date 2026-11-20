import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Toast from './components/Toast';

import Dashboard from './pages/Dashboard';
import ResourceOptimizer from './pages/ResourceOptimizer';
import WorkloadPrediction from './pages/WorkloadPrediction';
import UsageAnalytics from './pages/UsageAnalytics';
import Recommendations from './pages/Recommendations';
import Research from './pages/Research';

import api from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [dashboardData, setDashboardData] = useState(null);
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [toast, setToast] = useState(null);

  const showToast = (message, type = 'info') => {
    setToast({ message, type });
    setTimeout(() => {
      setToast(null);
    }, 4500);
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    try {
      const data = await api.getDashboard();
      setDashboardData(data);
    } catch (err) {
      console.error(err);
      showToast('Could not connect to backend API. Please verify backend is running on :8000', 'error');
    }
  };

  // Run AI Optimization from dashboard
  const handleRunOptimization = async () => {
    try {
      setIsOptimizing(true);
      const currentKpi = dashboardData?.kpi;
      const res = await api.optimizeResources({
        cpu_utilization: currentKpi?.current_cpu_utilization || 85.0,
        memory_utilization: 78.0,
        network_usage: 220.0,
        request_count: dashboardData?.statistics?.avg_requests || 21600,
        active_users: dashboardData?.statistics?.avg_active_users || 2160,
        current_instances: currentKpi?.current_instances || 8,
        current_instance_type: 'c5.xlarge',
        safety_margin: 0.15,
        force_homogeneous: false
      });

      // Update dashboard state with fresh optimization
      if (dashboardData && res?.optimization) {
        setDashboardData({
          ...dashboardData,
          default_optimization: res.optimization,
          tier_breakdown: res.optimization.tier_breakdown,
          kpi: {
            ...dashboardData.kpi,
            current_monthly_cost: res.optimization.current.monthly_cost,
            optimized_monthly_cost: res.optimization.optimized.monthly_cost,
            monthly_savings: res.optimization.savings.monthly,
            savings_percentage: res.optimization.savings.percentage,
            optimized_cpu_utilization: res.optimization.optimized.cpu_utilization,
            optimized_instances: res.optimization.optimized.instances,
            predicted_cpu: res.prediction.predicted_cpu,
            predicted_memory: res.prediction.predicted_memory,
          },
          recommendations: res.recommendations || dashboardData.recommendations
        });
      }
      showToast('Cloud fleet optimized: 3-Tier allocation right-sized with 15% safety headroom.', 'success');
    } catch (err) {
      console.error(err);
      showToast('Optimization failed', 'error');
    } finally {
      setIsOptimizing(false);
    }
  };

  // Regenerate dataset handler
  const handleRegenerateData = async () => {
    try {
      setIsRegenerating(true);
      await api.regenerateData();
      await fetchDashboard();
      showToast('Live telemetry refreshed and synced with ML optimizer.', 'success');
    } catch (err) {
      console.error(err);
      showToast('Failed to refresh telemetry', 'error');
    } finally {
      setIsRegenerating(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col text-slate-900 selection:bg-indigo-100 selection:text-indigo-900">
      {/* Top Header */}
      <Navbar
        activeTab={activeTab}
        onRegenerateData={handleRegenerateData}
        isRegenerating={isRegenerating}
        onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
      />

      <div className="flex flex-1 overflow-hidden">
        {/* Responsive Sidebar */}
        <Sidebar 
          activeTab={activeTab} 
          setActiveTab={setActiveTab}
          isOpen={sidebarOpen}
          setIsOpen={setSidebarOpen}
        />

        {/* Main Content View */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8 bg-slate-50">
          <div className="max-w-6xl mx-auto">
            {activeTab === 'dashboard' && (
              <Dashboard
                dashboardData={dashboardData}
                onRunOptimization={handleRunOptimization}
                isOptimizing={isOptimizing}
                setActiveTab={setActiveTab}
              />
            )}

            {activeTab === 'optimizer' && (
              <ResourceOptimizer showToast={showToast} />
            )}

            {activeTab === 'prediction' && (
              <WorkloadPrediction showToast={showToast} />
            )}

            {activeTab === 'usage' && (
              <UsageAnalytics showToast={showToast} />
            )}

            {activeTab === 'recommendations' && (
              <Recommendations showToast={showToast} />
            )}

            {activeTab === 'research' && (
              <Research />
            )}
          </div>
        </main>
      </div>

      {/* Global Toast Notification */}
      <Toast toast={toast} onClose={() => setToast(null)} />
    </div>
  );
}
