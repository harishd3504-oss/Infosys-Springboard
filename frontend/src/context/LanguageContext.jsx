import React, { createContext, useState, useEffect, useContext } from 'react';
import translations from '../translations';

const LanguageContext = createContext();

export const useLanguage = () => useContext(LanguageContext);

export const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState(() => {
    return localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage') || 'English';
  });

  useEffect(() => {
    const saved = localStorage.getItem('targetLanguage') || localStorage.getItem('preferredLanguage');
    if (saved && translations[saved]) {
      setLanguage(saved);
    }
  }, []);

  const changeLanguage = (lang) => {
    if (translations[lang]) {
      setLanguage(lang);
      localStorage.setItem('targetLanguage', lang);
      localStorage.setItem('preferredLanguage', lang);
    }
  };

  const t = (key, defaultText) => {
    if (!key) return defaultText || '';
    
    // Direct match for current target language
    const currentDict = translations[language];
    if (currentDict && currentDict[key] !== undefined) {
      return currentDict[key];
    }
    
    // Check for badge prefix or sanitized key
    if (currentDict) {
      if (currentDict[`badge_${key}_name`]) return currentDict[`badge_${key}_name`];
      if (currentDict[`badge_${key}_desc`]) return currentDict[`badge_${key}_desc`];
    }

    // Fallback to English dictionary
    if (translations['English'] && translations['English'][key] !== undefined) {
      return translations['English'][key];
    }

    return defaultText || key;
  };

  return (
    <LanguageContext.Provider value={{ language, changeLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};
