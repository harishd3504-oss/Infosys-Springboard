import React from 'react';
import Sidebar from '../components/Sidebar';
import TutorWidget from '../components/TutorWidget';
import { useLanguage } from '../context/LanguageContext';

export default function AppLayout({ children }) {
  const { t } = useLanguage();

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 text-slate-900 dark:bg-[#0B1121] dark:text-slate-100 transition-colors">
      {/* Left Sidebar */}
      <Sidebar />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <main className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>

        {/* Footer */}
        <footer className="border-t border-slate-200 dark:border-slate-800/80 py-4 bg-white dark:bg-[#151F32] text-center text-xs text-slate-500 dark:text-slate-400 shrink-0">
          <p>{t('copyright')}</p>
        </footer>
      </div>

      {/* Floating AI Tutor */}
      <TutorWidget />
    </div>
  );
}
