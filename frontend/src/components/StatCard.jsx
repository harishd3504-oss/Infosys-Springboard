import React from 'react';

export default function StatCard({ icon: Icon, label, value, subtext, color = "emerald" }) {
  return (
    <div className="p-5 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm flex items-center justify-between">
      <div>
        <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{label}</p>
        <h4 className="text-2xl font-extrabold text-slate-900 dark:text-white mt-1">{value}</h4>
        {subtext && <p className="text-xs text-emerald-600 dark:text-emerald-400 mt-1 font-medium">{subtext}</p>}
      </div>
      <div className="w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-100 dark:border-emerald-900/40 flex items-center justify-center text-emerald-600 dark:text-emerald-400 shrink-0">
        {Icon && <Icon className="w-6 h-6" />}
      </div>
    </div>
  );
}
