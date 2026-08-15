import React, { createContext, useState, useEffect, useContext } from 'react';
import api from '../services/api';
import { useLanguage } from './LanguageContext';

const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const { changeLanguage } = useLanguage();

  useEffect(() => {
    const fetchUser = async () => {
      const token = localStorage.getItem('token');
      if (token) {
        try {
          const res = await api.get('/auth/profile');
          setUser(res.data);
          if (res.data.preferred_language || res.data.native_language) {
            changeLanguage(res.data.preferred_language || res.data.native_language);
          }
        } catch (error) {
          console.error('Failed to fetch profile', error);
          localStorage.removeItem('token');
        }
      }
      setLoading(false);
    };

    fetchUser();
  }, []);

  const login = async (email, password) => {
    const res = await api.post('/auth/login', { email, password });
    const token = res.data.token || res.data.access_token;
    localStorage.setItem('token', token);
    setUser(res.data.user);
    if (res.data.user?.preferredLanguage || res.data.user?.native_language) {
      changeLanguage(res.data.user.preferredLanguage || res.data.user.native_language);
    }
    return res.data;
  };

  const register = async (userData) => {
    const payload = {
      full_name: userData.fullName || userData.full_name || 'Learner',
      email: userData.email,
      password: userData.password,
      native_language: userData.preferredLanguage || userData.nativeLanguage || userData.native_language || 'Hindi'
    };
    const res = await api.post('/auth/register', payload);
    const token = res.data.token || res.data.access_token;
    if (token) {
      localStorage.setItem('token', token);
      setUser(res.data.user);
    }
    return res.data;
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  const updateLanguage = async (language) => {
    await api.post('/auth/update-language', { language });
    setUser(prev => prev ? { ...prev, learning_language: language } : prev);
  };

  const markOnboarded = async (level) => {
    await api.post('/auth/mark-onboarded', { level });
    setUser(prev => prev ? { ...prev, is_onboarded: true, current_level: level } : prev);
  };

  return (
    <AuthContext.Provider value={{ user, setUser, loading, login, register, logout, updateLanguage, markOnboarded }}>
      {children}
    </AuthContext.Provider>
  );
};
