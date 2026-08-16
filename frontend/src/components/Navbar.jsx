import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { useLanguage } from '../context/LanguageContext';
import { 
  BookOpen, Flame, Award, Sun, Moon, LogOut, User as UserIcon, 
  Sparkles, LayoutDashboard, Route, Mic, BarChart2, ShieldAlert
} from 'lucide-react';

export default function Navbar() {
  const { user, logout, isAuthenticated } = useAuth();
  const { darkMode, toggleDarkMode } = useTheme();
  const { t } = useLanguage();
  const navigate = useNavigate();
  const location = useLocation();
  const [dropdownOpen, setDropdownOpen] = useState(false);

  const navLinks = [
    { labelKey: 'sidebarDashboard', name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { labelKey: 'sidebarLearningPlan', name: 'Learning Path', path: '/learning-path', icon: Route },
    { labelKey: 'sidebarLearningModules', name: 'Lessons', path: '/lessons', icon: BookOpen },
    { labelKey: 'sidebarVoicePractice', name: 'Voice Practice', path: '/voice-practice', icon: Mic },
    { labelKey: 'sidebarAchievements', name: 'Progress', path: '/progress', icon: BarChart2 },
  ];

  if (user?.role === 'Admin') {
    navLinks.push({ labelKey: 'sidebarAdmin', name: 'Admin Panel', path: '/admin', icon: ShieldAlert });
  }

  const currentLevelLabel = user?.current_level === 'Intermediate'
    ? t('levelIntermediate')
    : user?.current_level === 'Advanced'
    ? t('levelAdvanced')
    : t('levelBeginner');

  return (
    <nav className="sticky top-0 z-40 bg-white/80 dark:bg-[#18181B]/80 backdrop-blur-md border-b border-gray-200/80 dark:border-zinc-800 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Brand Logo */}
          <Link to={isAuthenticated ? "/dashboard" : "/"} className="flex items-center gap-2.5">
            <img src="/logo.png" alt="Sahaayak Logo" className="w-10 h-10 object-contain drop-shadow-sm" />
            <div>
              <span className="text-xl font-bold tracking-tight bg-gradient-to-r from-gray-900 via-gray-800 to-emerald-700 dark:from-white dark:to-emerald-400 bg-clip-text text-transparent">
                {t('appName') || 'Sahaayak'}
              </span>
              <span className="hidden sm:inline-block ml-2 text-xs px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400 font-medium">
                {t('platformTagline') || 'AI Literacy'}
              </span>
            </div>
          </Link>

          {/* Navigation Links */}
          {isAuthenticated && (
            <div className="hidden md:flex items-center gap-1">
              {navLinks.map((link) => {
                const Icon = link.icon;
                const active = location.pathname === link.path;
                return (
                  <Link
                    key={link.path}
                    to={link.path}
                    className={`flex items-center gap-2 px-3 py-2 rounded-xl text-sm font-medium transition-all ${
                      active 
                        ? 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400 font-bold' 
                        : 'text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-zinc-800'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    {t(link.labelKey) || link.name}
                  </Link>
                );
              })}
            </div>
          )}

          {/* Right Action Icons & Profile */}
          <div className="flex items-center gap-3">
            
            {/* Gamification Stats */}
            {isAuthenticated && user && (
              <div className="flex items-center gap-2 mr-2">
                {/* Streak Counter */}
                <div className="flex items-center gap-1 px-3 py-1.5 rounded-full bg-amber-50 dark:bg-amber-950/40 border border-amber-200/60 dark:border-amber-900/40 text-amber-700 dark:text-amber-400 text-xs font-semibold">
                  <Flame className="w-4 h-4 fill-amber-500 text-amber-500 animate-pulse" />
                  <span>{user.streak_days ?? 0} {t('days').substring(0, 1) || 'd'}</span>
                </div>
                
                {/* XP Badge */}
                <div className="flex items-center gap-1 px-3 py-1.5 rounded-full bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 dark:border-emerald-900/40 text-emerald-700 dark:text-emerald-400 text-xs font-semibold">
                  <Award className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                  <span>{user.xp || 0} XP</span>
                </div>
              </div>
            )}

            {/* Dark Mode Toggle */}
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-xl text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors"
              title="Toggle Dark Mode"
            >
              {darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </button>

            {/* User Dropdown / Auth CTA */}
            {isAuthenticated ? (
              <div className="relative">
                <button
                  onClick={() => setDropdownOpen(!dropdownOpen)}
                  className="flex items-center gap-2 p-1.5 rounded-xl hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors focus:outline-none"
                >
                  {user?.profile_photo ? (
                    <img 
                      src={user.profile_photo.startsWith('http') ? user.profile_photo : `http://localhost:8000${user.profile_photo}`} 
                      alt="Profile" 
                      className="w-8 h-8 rounded-lg object-cover"
                    />
                  ) : (
                    <div className="w-8 h-8 rounded-lg bg-gray-200 dark:bg-zinc-700 flex items-center justify-center font-semibold text-sm text-gray-700 dark:text-gray-200">
                      {user?.full_name ? user.full_name[0].toUpperCase() : 'U'}
                    </div>
                  )}
                </button>

                {dropdownOpen && (
                  <div className="absolute right-0 mt-2 w-56 bg-white dark:bg-[#1F1F23] rounded-2xl shadow-lg border border-gray-200 dark:border-zinc-800 py-2 z-50 animate-in fade-in slide-in-from-top-2">
                    <div className="px-4 py-2 border-b border-gray-100 dark:border-zinc-800">
                      <p className="text-sm font-semibold text-gray-900 dark:text-white truncate">{user?.full_name || t('learnerProfile')}</p>
                      <p className="text-xs text-gray-500 dark:text-gray-400 truncate">{user?.email}</p>
                      <div className="mt-1 flex items-center gap-1">
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-medium">
                          {currentLevelLabel}
                        </span>
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-gray-100 dark:bg-zinc-800 text-gray-600 dark:text-gray-300 font-medium">
                          {user?.learning_language || 'English'}
                        </span>
                      </div>
                    </div>

                    <button
                      onClick={() => { setDropdownOpen(false); logout(); navigate('/login'); }}
                      className="w-full text-left flex items-center gap-2 px-4 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors"
                    >
                      <LogOut className="w-4 h-4" />
                      {t('sidebarLogout') || 'Sign Out'}
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex items-center gap-2">
                <Link
                  to="/login"
                  className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-200 hover:text-emerald-600 transition-colors"
                >
                  {t('logIn') || 'Log In'}
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 text-sm font-medium text-white bg-emerald-600 hover:bg-emerald-700 rounded-xl shadow-md shadow-emerald-600/20 transition-colors"
                >
                  {t('getStartedBtn') || 'Get Started'}
                </Link>
              </div>
            )}

          </div>

        </div>
      </div>
    </nav>
  );
}
