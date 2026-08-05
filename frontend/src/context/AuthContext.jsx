import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/api';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('sahaayak_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState(() => localStorage.getItem('sahaayak_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      authService.getMe()
        .then((res) => {
          setUser(res.data);
          localStorage.setItem('sahaayak_user', JSON.stringify(res.data));
        })
        .catch(() => {
          logout();
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [token]);

  const login = async (email, password) => {
    const res = await authService.login({ email, password });
    const { access_token, user: userData } = res.data;
    localStorage.setItem('sahaayak_token', access_token);
    localStorage.setItem('sahaayak_user', JSON.stringify(userData));
    setToken(access_token);
    setUser(userData);
    return userData;
  };

  const register = async (name, email, password, nativeLanguage) => {
    const res = await authService.register({
      full_name: name,
      email,
      password,
      native_language: nativeLanguage
    });
    const { access_token, user: userData } = res.data;
    localStorage.setItem('sahaayak_token', access_token);
    localStorage.setItem('sahaayak_user', JSON.stringify(userData));
    setToken(access_token);
    setUser(userData);
    return userData;
  };

  const updateLanguage = async (language) => {
    await authService.updateLanguage(language);
    if (user) {
      const updated = { ...user, learning_language: language };
      setUser(updated);
      localStorage.setItem('sahaayak_user', JSON.stringify(updated));
    }
  };

  const markOnboarded = (level) => {
    if (user) {
      const updated = { ...user, is_onboarded: true, current_level: level };
      setUser(updated);
      localStorage.setItem('sahaayak_user', JSON.stringify(updated));
    }
  };

  const logout = () => {
    localStorage.removeItem('sahaayak_token');
    localStorage.removeItem('sahaayak_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{
      user,
      token,
      loading,
      login,
      register,
      logout,
      updateLanguage,
      markOnboarded,
      isAuthenticated: !!token && !!user
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
