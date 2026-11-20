import React from 'react';
import { Layers, RefreshCw, Menu } from 'lucide-react';
import { NAV_ITEMS } from './Sidebar';

export default function Navbar({ 
  activeTab, 
  onRegenerateData, 
  isRegenerating,
  onToggleSidebar 
}) {
  const currentNav = NAV_ITEMS.find((item) => item.id === activeTab) || { label: 'Overview' };

  return (
    <header className="h-14 bg-white border-b border-slate-200 px-4 sm:px-6 flex items-center justify-between sticky top-0 z-30">
      {/* Brand & Mobile Hamburger */}
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleSidebar}
          className="lg:hidden p-1.5 -ml-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition"
          aria-label="Open sidebar"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-2.5">
          <div className="h-7 w-7 rounded-lg bg-indigo-600 flex items-center justify-center text-white shadow-xs">
            <Layers className="w-4 h-4" />
          </div>
          <span className="font-semibold text-base text-slate-900 tracking-tight">
            OptiCloud <span className="text-indigo-600 font-bold">AI</span>
          </span>
        </div>

        <div className="hidden sm:block h-4 w-px bg-slate-200 mx-1" />

        {/* Current Page Title */}
        <span className="hidden sm:inline-block text-sm font-medium text-slate-600">
          {currentNav.label}
        </span>
      </div>

      {/* Right Actions */}
      <div className="flex items-center gap-2">
        {/* Refresh Action */}
        <button
          onClick={onRegenerateData}
          disabled={isRegenerating}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-slate-700 bg-white hover:bg-slate-50 border border-slate-200 transition shadow-xs disabled:opacity-50"
          title="Refresh dataset from backend"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isRegenerating ? 'animate-spin text-indigo-600' : 'text-slate-500'}`} />
          <span className="hidden sm:inline">Refresh Data</span>
        </button>
      </div>
    </header>
  );
}
