import React from 'react';
import { Sparkles, Sun, Moon } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';
import { useTheme } from '../context/ThemeContext';

export default function PublicLayout({ children }) {
  const { t } = useLanguage();
  const { isDark, toggleTheme } = useTheme();

  return (
    <div 
      className="min-h-screen flex flex-col transition-colors duration-300 relative"
      style={{
        backgroundColor: 'var(--color-bg)',
        color: 'var(--color-text)'
      }}
    >
      {/* Top Navbar */}
      <header className="px-4 sm:px-6 py-4 flex items-center justify-between border-b" style={{ borderColor: 'var(--color-border)' }}>
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center shadow-lg shadow-emerald-600/30">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className="font-extrabold text-xl tracking-tight" style={{ color: 'var(--color-text)' }}>
            Sahaayak
          </span>
        </Link>
        <div className="flex items-center gap-2 sm:gap-3">
          {/* Light/Dark Mode Selector — embedded in navbar flow so it never overlaps Login or Get Started */}
          <button
            onClick={toggleTheme}
            title={isDark ? t('switchLight') : t('switchDark')}
            className="flex items-center gap-1.5 px-2.5 py-1.5 sm:px-3 sm:py-2 rounded-xl border transition-all duration-300 shadow-sm text-xs font-semibold hover:scale-105 active:scale-95"
            style={{
              backgroundColor: 'var(--color-surface)',
              borderColor: 'var(--color-border)',
              color: 'var(--color-text)',
            }}
          >
            {isDark ? (
              <>
                <Sun className="w-3.5 h-3.5 text-yellow-400" />
                <span className="hidden sm:inline text-xs">{t('sidebarLightMode')}</span>
              </>
            ) : (
              <>
                <Moon className="w-3.5 h-3.5 text-indigo-500" />
                <span className="hidden sm:inline text-xs">{t('sidebarDarkMode')}</span>
              </>
            )}
          </button>

          <Link 
            to="/login" 
            className="text-xs sm:text-sm font-semibold hover:text-emerald-500 transition-colors px-2 py-1"
            style={{ color: 'var(--color-text-muted)' }}
          >
            {t('loginBtn')}
          </Link>
          <Link 
            to="/register" 
            className="px-3 py-1.5 sm:px-4 sm:py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs sm:text-sm font-bold transition-all shadow-md shadow-emerald-600/20 whitespace-nowrap"
          >
            {t('getStartedBtn')}
          </Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex items-center justify-center px-4 py-10">
        {children}
      </main>

      <footer className="text-center text-xs py-4" style={{ color: 'var(--color-text-muted)' }}>
        {t('publicCopyright')}
      </footer>
    </div>
  );
}
