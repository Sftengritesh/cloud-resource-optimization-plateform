import React from 'react';
import { 
  LayoutDashboard, 
  SlidersHorizontal, 
  TrendingUp, 
  Activity, 
  Sparkles, 
  FileText,
  X
} from 'lucide-react';

export const NAV_ITEMS = [
  { id: 'dashboard', label: 'Overview', icon: LayoutDashboard },
  { id: 'optimizer', label: 'Resource Optimizer', icon: SlidersHorizontal },
  { id: 'prediction', label: 'Cost Predictor', icon: TrendingUp },
  { id: 'usage', label: 'Live Monitoring', icon: Activity },
  { id: 'recommendations', label: 'AI Suggestions', icon: Sparkles },
  { id: 'research', label: 'Research & Results', icon: FileText },
];

export default function Sidebar({ activeTab, setActiveTab, isOpen, setIsOpen }) {
  const handleNavClick = (id) => {
    setActiveTab(id);
    if (setIsOpen) setIsOpen(false); // Close on mobile after selection
  };

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-slate-900/20 backdrop-blur-xs z-40 lg:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Sidebar Container */}
      <aside className={`
        fixed top-0 bottom-0 left-0 z-50 w-60 bg-white border-r border-slate-200 p-4 flex flex-col justify-between transition-transform duration-200 ease-in-out lg:static lg:translate-x-0
        ${isOpen ? 'translate-x-0 shadow-xl lg:shadow-none' : '-translate-x-full lg:translate-x-0'}
      `}>
        <div className="space-y-6">
          {/* Mobile Header with Close button */}
          <div className="flex items-center justify-between lg:hidden pb-3 border-b border-slate-100">
            <span className="font-semibold text-sm text-slate-800">Menu</span>
            <button 
              onClick={() => setIsOpen(false)}
              className="p-1 rounded-md text-slate-500 hover:text-slate-800 hover:bg-slate-100"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Navigation Section */}
          <div className="space-y-1">
            <p className="px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Platform
            </p>
            <nav className="mt-2 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const isActive = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => handleNavClick(item.id)}
                    className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors text-left ${
                      isActive
                        ? 'bg-indigo-50 text-indigo-700 font-semibold'
                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                    }`}
                  >
                    <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-indigo-600' : 'text-slate-400'}`} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>
          </div>
        </div>

        {/* Minimal Footer */}
        <div className="pt-4 border-t border-slate-100 text-xs text-slate-400">
          <p className="font-medium text-slate-600">OptiCloud AI</p>
          <p className="text-[11px] text-slate-400 mt-0.5">Chandigarh University &bull; IEEE</p>
        </div>
      </aside>
    </>
  );
}
