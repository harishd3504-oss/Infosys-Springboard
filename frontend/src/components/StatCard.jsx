import React from 'react';

export default function StatCard({ icon: Icon, label, value, subtext, color = "emerald" }) {
  return (
    <div className="claude-card p-5 flex items-center justify-between">
      <div>
        <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">{label}</p>
        <h4 className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{value}</h4>
        {subtext && <p className="text-xs text-emerald-600 dark:text-emerald-400 mt-1 font-medium">{subtext}</p>}
      </div>
      <div className={`w-12 h-12 rounded-2xl bg-${color}-50 dark:bg-${color}-950/50 border border-${color}-100 dark:border-${color}-900/40 flex items-center justify-center text-${color}-600 dark:text-${color}-400 shrink-0`}>
        {Icon && <Icon className="w-6 h-6" />}
      </div>
    </div>
  );
}
