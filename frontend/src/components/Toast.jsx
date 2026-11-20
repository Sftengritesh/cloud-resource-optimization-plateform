import React from 'react';
import { CheckCircle2, AlertCircle, Info, X } from 'lucide-react';

export default function Toast({ toast, onClose }) {
  if (!toast) return null;

  const typeConfig = {
    success: {
      icon: CheckCircle2,
      border: 'border-emerald-200',
      bg: 'bg-white',
      iconColor: 'text-emerald-600',
    },
    error: {
      icon: AlertCircle,
      border: 'border-rose-200',
      bg: 'bg-white',
      iconColor: 'text-rose-600',
    },
    info: {
      icon: Info,
      border: 'border-slate-200',
      bg: 'bg-white',
      iconColor: 'text-indigo-600',
    },
  };

  const config = typeConfig[toast.type] || typeConfig.info;
  const Icon = config.icon;

  return (
    <div className={`fixed bottom-6 right-6 z-50 flex items-center gap-3 px-4 py-3 rounded-xl border ${config.border} ${config.bg} shadow-lg text-sm max-w-md animate-in fade-in slide-in-from-bottom-2 duration-200`}>
      <Icon className={`w-4 h-4 ${config.iconColor} shrink-0`} />
      <span className="text-slate-800 font-medium text-xs sm:text-sm">{toast.message}</span>
      <button 
        onClick={onClose} 
        className="text-slate-400 hover:text-slate-700 ml-auto transition p-1"
        aria-label="Close notification"
      >
        <X className="w-3.5 h-3.5" />
      </button>
    </div>
  );
}
