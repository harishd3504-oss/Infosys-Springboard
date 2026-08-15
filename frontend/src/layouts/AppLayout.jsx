import React from 'react';
import Sidebar from '../components/Sidebar';
import TutorWidget from '../components/TutorWidget';
import TopBar from '../components/TopBar';
import { useLanguage } from '../context/LanguageContext';

export default function AppLayout({ children }) {
  const { t } = useLanguage();

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 text-slate-900 dark:bg-[#0B1121] dark:text-slate-100 transition-colors">
      {/* Left Sidebar */}
      <Sidebar />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Authenticated Top Navbar (Language Selector, Notifications, Theme Mode) */}
        <header className="px-4 sm:px-8 py-3 border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-[#151F32]/80 backdrop-blur-md flex items-center justify-between z-30 shrink-0">
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400 uppercase tracking-wider hidden sm:inline">
              {t('appName')} • {t('platformTagline') || 'AI Literacy Platform'}
            </span>
          </div>
          <div className="flex items-center gap-3">
            <TopBar isEmbedded={true} />
          </div>
        </header>

        <main className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>

        {/* Footer */}
        <footer className="border-t border-slate-200 dark:border-slate-800/80 py-3 bg-white dark:bg-[#151F32] text-center text-xs text-slate-500 dark:text-slate-400 shrink-0">
          <p>{t('copyright')}</p>
        </footer>
      </div>

      {/* Floating AI Tutor */}
      <TutorWidget />
    </div>
  );
}
