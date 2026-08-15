import React, { useState, useEffect, useRef } from 'react';
import { Sun, Moon, Bell, CheckCircle2, Award, BookOpen, AlertCircle, Trash2, X } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { notificationService } from '../services/api';

const TopBar = () => {
  const { isDark, toggleTheme } = useTheme();
  const { user } = useAuth();
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);
  const dropdownRef = useRef(null);

  useEffect(() => {
    if (user) {
      fetchNotifications();
      const interval = setInterval(fetchNotifications, 20000); // refresh every 20s
      return () => clearInterval(interval);
    }
  }, [user]);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowNotifications(false);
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
      // Quiet fail if not logged in or backend booting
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

  return (
    <div className="fixed top-0 right-0 z-40 p-3.5 flex items-center gap-2.5">
      
      {/* Notification Bell Dropdown */}
      {user && (
        <div className="relative" ref={dropdownRef}>
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            title="Notifications"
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
                  <h4 className="font-bold text-sm">Notifications</h4>
                  {unreadCount > 0 && (
                    <span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 font-semibold">
                      {unreadCount} new
                    </span>
                  )}
                </div>
                {unreadCount > 0 && (
                  <button
                    onClick={handleMarkAllRead}
                    className="text-xs text-emerald-500 hover:text-emerald-400 font-medium"
                  >
                    Mark all read
                  </button>
                )}
              </div>

              <div className="mt-3 max-h-72 overflow-y-auto space-y-2.5 pr-1">
                {notifications.length === 0 ? (
                  <div className="text-center py-6 text-xs text-gray-400">
                    <p>No notifications yet</p>
                    <p className="text-[11px] mt-1 text-gray-500">Complete lessons to earn badges & updates!</p>
                  </div>
                ) : (
                  notifications.map((notif) => (
                    <div
                      key={notif.id}
                      onClick={() => !notif.is_read && handleMarkRead(notif.id)}
                      className={`p-2.5 rounded-xl border transition-all cursor-pointer flex gap-3 items-start ${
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
                        <p className="font-semibold text-xs leading-tight">{notif.title}</p>
                        <p className="text-[11px] mt-0.5 text-gray-400 line-clamp-2">{notif.message}</p>
                      </div>
                      {!notif.is_read && (
                        <span className="w-2 h-2 rounded-full bg-emerald-500 shrink-0 mt-1.5" />
                      )}
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Theme Toggle Button */}
      <button
        onClick={toggleTheme}
        title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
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
            <span className="hidden sm:inline text-xs">Light</span>
          </>
        ) : (
          <>
            <Moon className="w-4 h-4 text-indigo-500" />
            <span className="hidden sm:inline text-xs">Dark</span>
          </>
        )}
      </button>
    </div>
  );
};

export default TopBar;
