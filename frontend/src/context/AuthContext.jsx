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
          const lang = res.data.learning_language || res.data.preferred_language || res.data.native_language;
          if (lang) {
            changeLanguage(lang);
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
    const refreshToken = res.data.refresh_token;
    if (token) localStorage.setItem('token', token);
    if (refreshToken) localStorage.setItem('refreshToken', refreshToken);
    setUser(res.data.user);
    const lang = res.data.user?.learning_language || res.data.user?.preferredLanguage || res.data.user?.native_language;
    if (lang) {
      changeLanguage(lang);
    }
    return res.data;
  };

  const register = async (userData) => {
    const payload = {
      full_name: userData.fullName || userData.full_name || 'Learner',
      email: userData.email,
      password: userData.password,
      native_language: userData.native_language || userData.nativeLanguage || 'Hindi'
    };
    const res = await api.post('/auth/register', payload);
    const token = res.data.token || res.data.access_token;
    const refreshToken = res.data.refresh_token;
    if (token) localStorage.setItem('token', token);
    if (refreshToken) localStorage.setItem('refreshToken', refreshToken);
    if (token) {
      setUser(res.data.user);
    }
    return res.data;
  };

  const logout = () => {
    const refreshToken = localStorage.getItem('refreshToken');
    if (refreshToken) {
      api.post('/auth/logout', { refresh_token: refreshToken }).catch(() => {});
    }
    localStorage.removeItem('token');
    localStorage.removeItem('refreshToken');
    setUser(null);
  };


  const updateLanguage = async (language) => {
    await api.post('/auth/update-language', { language });
    setUser(prev => prev ? { ...prev, learning_language: language } : prev);
    changeLanguage(language);
  };

  const updateLevel = async (level) => {
    try {
      await api.post('/auth/update-level', { level });
    } catch (e) {
      console.warn("Could not sync level to backend", e);
    }
    setUser(prev => prev ? { ...prev, current_level: level } : prev);
  };

  const markOnboarded = async (level) => {
    await api.post('/auth/mark-onboarded', { level });
    setUser(prev => prev ? { ...prev, is_onboarded: true, current_level: level || prev.current_level } : prev);
  };

  const uploadPhoto = async (fileOrData) => {
    let res;
    if (typeof fileOrData === 'string') {
      res = await api.post('/auth/upload-photo', { photo_data: fileOrData });
    } else {
      const formData = new FormData();
      formData.append('file', fileOrData);
      res = await api.post('/auth/upload-photo', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
    }
    const updated = res.data?.user || res.data;
    const photo = updated.profile_photo || updated.profile_picture || res.data?.profile_photo || res.data?.profile_picture;
    setUser(prev => prev ? {
      ...prev,
      profile_photo: photo,
      profile_picture: photo
    } : prev);
    return res.data;
  };

  return (
    <AuthContext.Provider value={{ user, setUser, loading, login, register, logout, updateLanguage, updateLevel, markOnboarded, uploadPhoto }}>
      {children}
    </AuthContext.Provider>
  );
};
