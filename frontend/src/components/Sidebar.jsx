import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { useLanguage } from '../context/LanguageContext';
import {
  LayoutDashboard, BookOpen, ClipboardList, BookMarked, PenLine,
  FileText, Mic, Map, Trophy, BarChart2, User, LogOut,
  Sparkles, Flame, ChevronLeft, ChevronRight, Globe, Sun, Moon, ShieldAlert
} from 'lucide-react';

const navItems = [
  { labelKey: 'sidebarDashboard', icon: LayoutDashboard, to: '/dashboard' },
  { labelKey: 'sidebarLearningModules', icon: BookOpen, to: '/lessons' },
  { labelKey: 'sidebarAssessment', icon: ClipboardList, to: '/assessment' },
  { labelKey: 'sidebarReadingPractice', icon: BookMarked, to: '/lessons?category=Reading' },
  { labelKey: 'sidebarWritingPractice', icon: PenLine, to: '/lessons?category=Sentences' },
  { labelKey: 'sidebarComprehension', icon: FileText, to: '/lessons?category=Conversation' },
  { labelKey: 'sidebarVoicePractice', icon: Mic, to: '/voice-practice' },
  { labelKey: 'sidebarLearningPlan', icon: Map, to: '/learning-path' },
  { labelKey: 'sidebarAchievements', icon: Trophy, to: '/progress' },
  { labelKey: 'sidebarReports', icon: BarChart2, to: '/reports' },
  { labelKey: 'sidebarProfile', icon: User, to: '/profile' },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const { isDark, toggleTheme } = useTheme();
  const { t, language } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const isActive = (to) => {
    const path = to.split('?')[0];
    return location.pathname === path;
  };

  const currentLevelLabel = user?.current_level === 'Intermediate'
    ? t('levelIntermediate')
    : user?.current_level === 'Advanced'
    ? t('levelAdvanced')
    : t('levelBeginner');

  const items = [...navItems];
  if (user?.role === 'Admin') {
    items.push({ labelKey: 'sidebarAdmin', icon: ShieldAlert, to: '/admin' });
  }

  return (
    <aside
      className={`relative flex flex-col h-screen sticky top-0 z-40 transition-all duration-300 ease-in-out
        ${collapsed ? 'w-[72px]' : 'w-[240px]'}
        bg-white dark:bg-gradient-to-b dark:from-[#0d1a12] dark:via-[#0f2016] dark:to-[#091410]
        border-r border-slate-200 dark:border-emerald-900/30 shadow-lg dark:shadow-2xl shrink-0`}
    >
      {/* Toggle button */}
      <button
        onClick={() => setCollapsed(c => !c)}
        className="absolute -right-3 top-16 z-50 w-6 h-6 rounded-full bg-emerald-600 text-white flex items-center justify-center shadow-lg hover:bg-emerald-500 transition-all"
      >
        {collapsed ? <ChevronRight className="w-3 h-3" /> : <ChevronLeft className="w-3 h-3" />}
      </button>

      {/* Logo */}
      <div className={`flex items-center gap-3 px-4 py-5 border-b border-slate-200 dark:border-emerald-900/30 ${collapsed ? 'justify-center' : ''}`}>
        <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center shadow-lg shadow-emerald-500/30 shrink-0">
          <Sparkles className="w-5 h-5 text-white" />
        </div>
        {!collapsed && (
          <div>
            <h1 className="text-slate-900 dark:text-white font-extrabold text-base leading-none tracking-tight">{t('appName')}</h1>
            <p className="text-emerald-600 dark:text-emerald-400/70 text-[10px] mt-0.5 font-medium">{t('platformTagline')}</p>
          </div>
        )}
      </div>

      {/* User Stats Strip */}
      {!collapsed && user && (
        <div className="mx-3 mt-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800/30 p-3 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-amber-400 to-orange-500 flex items-center justify-center text-white font-bold text-sm shrink-0 shadow">
            {(user.full_name || user.fullName || 'U')[0].toUpperCase()}
          </div>
          <div className="overflow-hidden">
            <p className="text-slate-900 dark:text-white font-semibold text-xs truncate">{user.full_name || user.fullName || t('learnerProfile')}</p>
            <div className="flex items-center gap-2 mt-0.5">
              <span className="flex items-center gap-0.5 text-amber-600 dark:text-amber-400 text-[10px] font-semibold">
                <Flame className="w-2.5 h-2.5" />{user.streak_days || 1}{t('days').substring(0, 1)}
              </span>
              <span className="flex items-center gap-0.5 text-emerald-600 dark:text-emerald-400 text-[10px] font-semibold">
                <Sparkles className="w-2.5 h-2.5" />{user.xp || 0} XP
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-4 px-2 space-y-0.5">
        {items.map(({ labelKey, icon: Icon, to }) => {
          const active = isActive(to);
          return (
            <Link
              key={labelKey}
              to={to}
              title={collapsed ? t(labelKey) : undefined}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all group
                ${active
                  ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20'
                  : 'text-slate-700 dark:text-emerald-100/60 hover:bg-emerald-50 dark:hover:bg-emerald-900/40 hover:text-emerald-700 dark:hover:text-emerald-100'
                }
                ${collapsed ? 'justify-center' : ''}`}
            >
              <Icon className={`w-4 h-4 shrink-0 transition-colors ${active ? 'text-white' : 'text-slate-500 dark:text-emerald-400/70 group-hover:text-emerald-600 dark:group-hover:text-emerald-300'}`} />
              {!collapsed && <span className="truncate">{t(labelKey)}</span>}
            </Link>
          );
        })}
      </nav>

      {/* Language + Level badges */}
      {!collapsed && user && (
        <div className="mx-3 mb-2 flex gap-2">
          <span className="flex-1 text-center text-[10px] py-1 rounded-lg bg-teal-50 dark:bg-teal-900/50 text-teal-700 dark:text-teal-300 font-semibold border border-teal-200 dark:border-teal-800/30 truncate px-1">
            <Globe className="w-2.5 h-2.5 inline mr-0.5" />
            {language}
          </span>
          <span className="flex-1 text-center text-[10px] py-1 rounded-lg bg-amber-50 dark:bg-amber-900/50 text-amber-700 dark:text-amber-300 font-semibold border border-amber-200 dark:border-amber-800/30 truncate px-1">
            {t('level')}: {currentLevelLabel}
          </span>
        </div>
      )}

      {/* Dark/Light Mode Toggle */}
      <div className={`px-2 pb-2 ${collapsed ? 'flex justify-center' : ''}`}>
        <button
          onClick={toggleTheme}
          title={isDark ? t('sidebarLightMode') : t('sidebarDarkMode')}
          className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all w-full
            text-slate-700 dark:text-emerald-100/70 hover:bg-slate-100 dark:hover:bg-emerald-900/40 hover:text-slate-900 dark:hover:text-emerald-100
            ${collapsed ? 'justify-center' : ''}`}
        >
          {isDark ? (
            <>
              <Sun className="w-4 h-4 shrink-0 text-amber-400" />
              {!collapsed && <span>{t('sidebarLightMode')}</span>}
            </>
          ) : (
            <>
              <Moon className="w-4 h-4 shrink-0 text-indigo-500" />
              {!collapsed && <span>{t('sidebarDarkMode')}</span>}
            </>
          )}
        </button>
      </div>

      {/* Logout */}
      <div className={`px-2 pb-4 border-t border-slate-200 dark:border-emerald-900/30 pt-3 ${collapsed ? 'flex justify-center' : ''}`}>
        <button
          onClick={handleLogout}
          title={collapsed ? t('sidebarLogout') : undefined}
          className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold text-red-600 dark:text-red-400/70 hover:text-red-700 dark:hover:text-red-300 hover:bg-red-50 dark:hover:bg-red-950/30 transition-all w-full
            ${collapsed ? 'justify-center' : ''}`}
        >
          <LogOut className="w-4 h-4 shrink-0" />
          {!collapsed && <span>{t('sidebarLogout')}</span>}
        </button>
      </div>
    </aside>
  );
}

