import React, { createContext, useState, useEffect, useContext } from 'react';
import translations from '../translations';

const LanguageContext = createContext();

export const useLanguage = () => useContext(LanguageContext);

export const LanguageProvider = ({ children }) => {
  // Check active session lock from sessionStorage
  const getStoredLock = () => {
    try {
      const stored = sessionStorage.getItem('session_language_lock');
      if (stored) {
        const parsed = JSON.parse(stored);
        if (parsed && parsed.isLocked && parsed.language) {
          // Check if current location is assessment or lesson
          const path = window.location.pathname;
          if (path.includes('/assessment') || path.includes('/lessons/')) {
            return parsed;
          } else {
            sessionStorage.removeItem('session_language_lock');
            localStorage.removeItem('session_language_lock');
          }
        }
      }
    } catch (e) {
      console.warn("Error reading language lock:", e);
    }
    return null;
  };

  const initialLock = getStoredLock();

  const [isLanguageLocked, setIsLanguageLocked] = useState(Boolean(initialLock?.isLocked));
  const [lockedLanguage, setLockedLanguage] = useState(initialLock?.language || null);
  const [lockReason, setLockReason] = useState(initialLock?.reason || '');

  const [language, setLanguage] = useState(() => {
    if (initialLock?.language && translations[initialLock.language]) {
      return initialLock.language;
    }
    return localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage') || 'English';
  });

  useEffect(() => {
    const lock = getStoredLock();
    if (lock?.isLocked && lock.language && translations[lock.language]) {
      setIsLanguageLocked(true);
      setLockedLanguage(lock.language);
      setLockReason(lock.reason || '');
      setLanguage(lock.language);
    } else {
      setIsLanguageLocked(false);
      setLockedLanguage(null);
      setLockReason('');
      const saved = localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage');
      if (saved && translations[saved]) {
        setLanguage(saved);
      }
    }
  }, []);

  const lockLanguage = (lang, reason = 'Active Assessment or Practice Session') => {
    const target = (lang && translations[lang]) ? lang : language;
    setIsLanguageLocked(true);
    setLockedLanguage(target);
    setLockReason(reason);
    setLanguage(target);

    const lockData = {
      isLocked: true,
      language: target,
      reason,
      timestamp: Date.now()
    };
    try {
      sessionStorage.setItem('session_language_lock', JSON.stringify(lockData));
    } catch (e) {
      console.warn("Error persisting session language lock:", e);
    }
  };

  const unlockLanguage = () => {
    setIsLanguageLocked(false);
    setLockedLanguage(null);
    setLockReason('');
    try {
      sessionStorage.removeItem('session_language_lock');
      localStorage.removeItem('session_language_lock');
    } catch (e) {
      console.warn("Error clearing session language lock:", e);
    }
  };


  const changeLanguage = (lang) => {
    if (isLanguageLocked) {
      console.warn(`[LanguageContext] Language is locked to ${lockedLanguage} during active session (${lockReason}). Language change ignored.`);
      return false;
    }
    if (translations[lang]) {
      setLanguage(lang);
      localStorage.setItem('targetLanguage', lang);
      localStorage.setItem('preferredLanguage', lang);
      return true;
    }
    return false;
  };

  const t = (key, defaultText) => {
    if (!key) return defaultText || '';
    
    // Direct match for current target language
    const currentDict = translations[language];
    if (currentDict && currentDict[key] !== undefined && currentDict[key] !== '') {
      return currentDict[key];
    }
    
    // Check for badge prefix or variations
    if (currentDict) {
      if (currentDict[`badge_${key}_name`]) return currentDict[`badge_${key}_name`];
      if (currentDict[`badge_${key}_desc`]) return currentDict[`badge_${key}_desc`];
      if (currentDict[key.replace(/^badge_/, '').replace(/_name$/, '')]) {
        return currentDict[key.replace(/^badge_/, '').replace(/_name$/, '')];
      }
    }

    // Fallback to English dictionary
    if (translations['English'] && translations['English'][key] !== undefined && translations['English'][key] !== '') {
      return translations['English'][key];
    }

    if (defaultText !== undefined) return defaultText;

    // Clean up if raw badge key was passed
    if (typeof key === 'string' && key.startsWith('badge_') && key.endsWith('_name')) {
      const clean = key.replace(/^badge_/, '').replace(/_name$/, '').replace(/_/g, ' ');
      return clean.charAt(0).toUpperCase() + clean.slice(1).toLowerCase();
    }

    return key;
  };

  return (
    <LanguageContext.Provider value={{ 
      language, 
      changeLanguage, 
      isLanguageLocked, 
      lockedLanguage, 
      lockReason, 
      lockLanguage, 
      unlockLanguage, 
      t 
    }}>
      {children}
    </LanguageContext.Provider>
  );
};

