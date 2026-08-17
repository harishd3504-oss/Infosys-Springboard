import React, { useState, useEffect, useRef } from 'react';
import { Sun, Moon, Bell, Globe, ChevronDown, Check, Lock } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { notificationService } from '../services/api';


const SUPPORTED_LANGUAGES = [
  { id: 'English', name: 'English', script: 'English', flag: '🇬🇧' },
  { id: 'Tamil', name: 'Tamil', script: 'தமிழ்', flag: '🇮🇳' },
  { id: 'Hindi', name: 'Hindi', script: 'हिंदी', flag: '🇮🇳' },
  { id: 'Telugu', name: 'Telugu', script: 'తెలుగు', flag: '🇮🇳' },
  { id: 'Kannada', name: 'Kannada', script: 'ಕನ್ನಡ', flag: '🇮🇳' },
  { id: 'Malayalam', name: 'Malayalam', script: 'മലയാളം', flag: '🇮🇳' },
  { id: 'Marathi', name: 'Marathi', script: 'मराठी', flag: '🇮🇳' },
  { id: 'Gujarati', name: 'Gujarati', script: 'ગુજરાતી', flag: '🇮🇳' },
  { id: 'Bengali', name: 'Bengali', script: 'বাংলা', flag: '🇮🇳' },
  { id: 'Punjabi', name: 'Punjabi', script: 'ਪੰਜਾਬੀ', flag: '🇮🇳' },
];

const TopBar = ({ isEmbedded = false }) => {
  const { isDark, toggleTheme } = useTheme();
  const { user, updateLanguage } = useAuth();
  const { language, changeLanguage, isLanguageLocked, lockedLanguage, lockReason, t } = useLanguage();

  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showLangMenu, setShowLangMenu] = useState(false);
  const [lockAlertToast, setLockAlertToast] = useState(false);

  const dropdownRef = useRef(null);
  const langDropdownRef = useRef(null);

  useEffect(() => {
    if (user) {
      fetchNotifications();
      const interval = setInterval(fetchNotifications, 20000);
      return () => clearInterval(interval);
    }
  }, [user]);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowNotifications(false);
      }
      if (langDropdownRef.current && !langDropdownRef.current.contains(event.target)) {
        setShowLangMenu(false);
        setLockAlertToast(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const fetchNotifications = async () => {
    try {
      const [listRes, countRes] = await Promise.all([
        notificationService.getNotifications(),
        notificationService.getUnreadCount()
      ]);
      setNotifications(listRes.data || []);
      setUnreadCount(countRes.data?.unread_count || 0);
    } catch (err) {
      // Quiet fail
    }
  };

  const handleMarkRead = async (id) => {
    try {
      await notificationService.markRead(id);
      setNotifications(prev =>
        prev.map(n => n.id === id ? { ...n, is_read: true } : n)
      );
      setUnreadCount(prev => Math.max(0, prev - 1));
    } catch (err) {
      console.error(err);
    }
  };

  const handleMarkAllRead = async () => {
    try {
      await notificationService.markAllRead();
      setNotifications(prev => prev.map(n => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSelectLanguage = (langId) => {
    if (isLanguageLocked) {
      return;
    }
    changeLanguage(langId);
    if (user && updateLanguage) {
      updateLanguage(langId).catch(() => {});
    }
    setShowLangMenu(false);
  };

  const toggleLanguageDropdown = () => {
    if (isLanguageLocked) {
      setLockAlertToast(true);
      setTimeout(() => setLockAlertToast(false), 3500);
      return;
    }
    setShowLangMenu(!showLangMenu);
  };

  const currentLangObj = SUPPORTED_LANGUAGES.find(l => l.id === language) || SUPPORTED_LANGUAGES[0];

  return (
    <div className={isEmbedded ? "flex items-center gap-2.5" : "fixed top-0 right-0 z-40 p-3.5 flex items-center gap-2.5"}>
      
      {/* Language Switcher Dropdown — ONLY for authenticated users */}
      {user && (
        <div className="relative" ref={langDropdownRef}>
          <button
            onClick={toggleLanguageDropdown}
            title={
              isLanguageLocked 
                ? (t('languageLockedNotice') || `Target language is locked to ${lockedLanguage || language} for your active learning journey.`) 
                : (t('languageSwitcherTitle') || 'Language')
            }
            className={`flex items-center gap-1.5 px-3 py-2 rounded-xl border transition-all duration-200 shadow-sm text-xs font-semibold ${
              isLanguageLocked
                ? 'border-amber-500/50 bg-amber-500/10 text-amber-600 dark:text-amber-400 hover:bg-amber-500/20 cursor-pointer'
                : 'hover:scale-105 active:scale-95'
            }`}
            style={!isLanguageLocked ? {
              backgroundColor: 'var(--color-surface)',
              borderColor: 'var(--color-border)',
              color: 'var(--color-text)',
            } : undefined}
          >
            {isLanguageLocked ? (
              <Lock className="w-3.5 h-3.5 text-amber-500 shrink-0" />
            ) : (
              <Globe className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
            )}
            <span className="hidden sm:inline">{currentLangObj.name}</span>
            <span className="sm:hidden">{currentLangObj.flag}</span>
            {isLanguageLocked ? (
              <span className="text-[10px] uppercase tracking-wider font-extrabold px-1.5 py-0.5 bg-amber-500/20 text-amber-600 dark:text-amber-400 rounded-md">
                {t('languageLockedBadge') || 'LOCKED'}
              </span>
            ) : (
              <ChevronDown className="w-3 h-3 opacity-60" />
            )}
          </button>

          {/* Locked Notice Toast */}
          {lockAlertToast && (
            <div className="absolute right-0 mt-2 w-72 p-3.5 rounded-2xl bg-amber-950/95 text-amber-200 border border-amber-500/50 shadow-2xl text-xs z-50 animate-in fade-in slide-in-from-top-2">
              <div className="flex items-start gap-2.5">
                <Lock className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                <div className="space-y-1.5">
                  <p className="font-bold text-amber-300">
                    {t('languageLockedModalTitle') || 'Target Language Locked'}
                  </p>
                  <p className="text-[11px] text-amber-200/90 leading-relaxed">
                    {t('languageLockedNotice') || 'Target language is locked for your current learning journey. To change your language, return to language setup from your profile.'}
                  </p>
                  <a
                    href="/profile"
                    onClick={() => setLockAlertToast(false)}
                    className="inline-block mt-1 text-[11px] font-bold text-emerald-400 hover:text-emerald-300 underline"
                  >
                    {t('sidebarProfile') || 'Go to Profile Settings'} &rarr;
                  </a>
                </div>
              </div>
            </div>
          )}

          {!isLanguageLocked && showLangMenu && (
            <div
              className="absolute right-0 mt-2 w-48 rounded-2xl shadow-2xl border p-2 text-xs z-50 animate-in fade-in slide-in-from-top-2 max-h-80 overflow-y-auto"
              style={{
                backgroundColor: 'var(--color-surface)',
                borderColor: 'var(--color-border)',
                color: 'var(--color-text)'
              }}
            >
              <div className="px-2 py-1.5 font-bold text-[11px] opacity-60 border-b mb-1" style={{ borderColor: 'var(--color-border)' }}>
                {t('languageSwitcherTitle') || 'Select Language'}
              </div>
              {SUPPORTED_LANGUAGES.map((lang) => {
                const isSelected = language === lang.id;
                return (
                  <button
                    key={lang.id}
                    onClick={() => handleSelectLanguage(lang.id)}
                    className={`w-full text-left px-2.5 py-2 rounded-xl flex items-center justify-between transition-colors ${
                      isSelected 
                        ? 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold'
                        : 'hover:bg-black/5 dark:hover:bg-white/5 opacity-85'
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      <span>{lang.flag}</span>
                      <span>{lang.script} ({lang.name})</span>
                    </div>
                    {isSelected && <Check className="w-3.5 h-3.5 text-emerald-500" />}
                  </button>
                );
              })}
            </div>
          )}
        </div>
      )}


      {/* Notification Bell Dropdown — ONLY for authenticated users */}
      {user && (
        <div className="relative" ref={dropdownRef}>
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            title={t('notifications')}
            className="relative p-2.5 rounded-xl border transition-all duration-200 shadow-sm hover:scale-105 active:scale-95 flex items-center justify-center"
            style={{
              backgroundColor: 'var(--color-surface)',
              borderColor: 'var(--color-border)',
              color: 'var(--color-text)',
            }}
          >
            <Bell className="w-4 h-4 text-emerald-500" />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 bg-emerald-500 text-white text-[10px] font-bold w-4 h-4 rounded-full flex items-center justify-center animate-pulse">
                {unreadCount > 9 ? '9+' : unreadCount}
              </span>
            )}
          </button>

          {/* Notification Menu */}
          {showNotifications && (
            <div 
              className="absolute right-0 mt-2 w-80 sm:w-96 rounded-2xl shadow-2xl border p-4 text-sm z-50 animate-in fade-in slide-in-from-top-2"
              style={{
                backgroundColor: 'var(--color-surface)',
                borderColor: 'var(--color-border)',
                color: 'var(--color-text)'
              }}
            >
              <div className="flex items-center justify-between pb-3 border-b" style={{ borderColor: 'var(--color-border)' }}>
                <div className="flex items-center gap-2">
                  <h4 className="font-bold text-sm">{t('notifications')}</h4>
                  {unreadCount > 0 && (
                    <span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 font-semibold">
                      {unreadCount} {t('newBadge') || 'new'}
                    </span>
                  )}
                </div>
                {unreadCount > 0 && (
                  <button
                    onClick={handleMarkAllRead}
                    className="text-xs text-emerald-500 hover:text-emerald-400 font-bold px-2 py-1 rounded-lg hover:bg-emerald-500/10 transition-colors"
                  >
                    {t('markAllRead') || 'Mark all as read'}
                  </button>
                )}
              </div>

              <div className="mt-3 max-h-72 overflow-y-auto space-y-2.5 pr-1">
                {notifications.length === 0 ? (
                  <div className="text-center py-6 text-xs text-gray-400">
                    <p>{t('noNotifications')}</p>
                    <p className="text-[11px] mt-1 text-gray-500">{t('noNotificationsDesc')}</p>
                  </div>
                ) : (
                  notifications.map((notif) => (
                    <div
                      key={notif.id}
                      onClick={() => !notif.is_read && handleMarkRead(notif.id)}
                      className={`p-3 rounded-xl border transition-all flex gap-3 items-start ${
                        notif.is_read 
                          ? 'opacity-60 bg-transparent' 
                          : 'bg-emerald-500/10 border-emerald-500/30'
                      }`}
                      style={{
                        borderColor: notif.is_read ? 'var(--color-border)' : undefined
                      }}
                    >
                      <span className="text-lg leading-none shrink-0 mt-0.5">{notif.icon || '📢'}</span>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between gap-2">
                          <p className="font-semibold text-xs leading-tight">{notif.title}</p>
                          {!notif.is_read ? (
                            <button
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                handleMarkRead(notif.id);
                              }}
                              className="shrink-0 text-[10px] px-2 py-0.5 rounded-lg bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500/30 font-bold transition-all"
                            >
                              {t('markAsRead') || 'Mark as Read'}
                            </button>
                          ) : (
                            <span className="shrink-0 text-[10px] text-gray-400 font-medium">{t('readStatus') || 'Read'}</span>
                          )}
                        </div>
                        <p className="text-[11px] mt-1 text-gray-400 line-clamp-2">{notif.message}</p>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Theme Toggle Button — Always visible (public + authenticated) */}
      <button
        onClick={toggleTheme}
        title={isDark ? t('switchLight') : t('switchDark')}
        className="flex items-center gap-2 px-3 py-2 rounded-xl border transition-all duration-300 shadow-sm text-sm font-medium hover:scale-105 active:scale-95"
        style={{
          backgroundColor: 'var(--color-surface)',
          borderColor: 'var(--color-border)',
          color: 'var(--color-text)',
        }}
      >
        {isDark ? (
          <>
            <Sun className="w-4 h-4 text-yellow-400" />
            <span className="hidden sm:inline text-xs">{t('sidebarLightMode')}</span>
          </>
        ) : (
          <>
            <Moon className="w-4 h-4 text-indigo-500" />
            <span className="hidden sm:inline text-xs">{t('sidebarDarkMode')}</span>
          </>
        )}
      </button>
    </div>
  );
};

export default TopBar;
