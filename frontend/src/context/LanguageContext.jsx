import React, { createContext, useState, useEffect, useContext } from 'react';
import translations from '../translations';

const LanguageContext = createContext();

export const useLanguage = () => useContext(LanguageContext);

export const LanguageProvider = ({ children }) => {
  // Global lock state stored in localStorage / sessionStorage
  const getStoredLock = () => {
    try {
      // In Sahaayak, target language is globally locked once onboarding is complete or target language is set
      const isExplicitUnlock = sessionStorage.getItem('language_reconfiguration_active');
      if (isExplicitUnlock === 'true') {
        return { isLocked: false, language: null, reason: 'Reconfiguration' };
      }

      const savedLang = localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage');
      if (savedLang && translations[savedLang]) {
        return {
          isLocked: true,
          language: savedLang,
          reason: 'Active Learning Journey'
        };
      }
    } catch (e) {
      console.warn("Error reading language lock:", e);
    }
    return { isLocked: false, language: null, reason: '' };
  };

  const [language, setLanguage] = useState(() => {
    const saved = localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage') || 'English';
    return translations[saved] ? saved : 'English';
  });

  const [isLanguageLocked, setIsLanguageLocked] = useState(() => {
    const lock = getStoredLock();
    return Boolean(lock.isLocked);
  });

  const [lockedLanguage, setLockedLanguage] = useState(() => {
    const lock = getStoredLock();
    return lock.language || language;
  });

  const [lockReason, setLockReason] = useState(() => {
    const lock = getStoredLock();
    return lock.reason || 'Active Learning Journey';
  });

  useEffect(() => {
    const saved = localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage');
    if (saved && translations[saved]) {
      setLanguage(saved);
      setLockedLanguage(saved);
      const isExplicitUnlock = sessionStorage.getItem('language_reconfiguration_active') === 'true';
      setIsLanguageLocked(!isExplicitUnlock);
    }
  }, []);

  const lockLanguage = (lang, reason = 'Active Learning Journey') => {
    const target = (lang && translations[lang]) ? lang : language;
    setIsLanguageLocked(true);
    setLockedLanguage(target);
    setLockReason(reason);
    setLanguage(target);
    try {
      localStorage.setItem('targetLanguage', target);
      localStorage.setItem('preferredLanguage', target);
      sessionStorage.removeItem('language_reconfiguration_active');
      sessionStorage.setItem('session_language_lock', JSON.stringify({
        isLocked: true,
        language: target,
        reason,
        timestamp: Date.now()
      }));
    } catch (e) {
      console.warn("Error persisting language lock:", e);
    }
  };

  const unlockLanguage = () => {
    setIsLanguageLocked(false);
    setLockedLanguage(null);
    setLockReason('');
    try {
      sessionStorage.setItem('language_reconfiguration_active', 'true');
      sessionStorage.removeItem('session_language_lock');
    } catch (e) {
      console.warn("Error unlocking language:", e);
    }
  };

  const changeLanguage = (lang, force = false) => {
    if (isLanguageLocked && !force) {
      console.warn(`[LanguageContext] Language is locked to ${lockedLanguage} during active learning journey.`);
      return false;
    }
    if (translations[lang]) {
      setLanguage(lang);
      setLockedLanguage(lang);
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

    if (defaultText !== undefined && defaultText !== null) return defaultText;

    // Clean up if raw badge key was passed
    if (typeof key === 'string' && key.startsWith('badge_') && key.endsWith('_name')) {
      const clean = key.replace(/^badge_/, '').replace(/_name$/, '').replace(/_/g, ' ');
      return clean.charAt(0).toUpperCase() + clean.slice(1).toLowerCase();
    }

    // Convert camelCase or snake_case key to human readable format
    if (typeof key === 'string' && (/^[a-z]+([A-Z0-9][a-z0-9]*)+$/.test(key) || key.includes('_'))) {
      return key
        .replace(/_/g, ' ')
        .replace(/([A-Z])/g, ' $1')
        .replace(/^./, str => str.toUpperCase())
        .trim();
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
