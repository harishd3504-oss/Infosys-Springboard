import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import TopBar from '../components/TopBar';

import Login from '../pages/Login';
import Register from '../pages/Register';
import Dashboard from '../pages/Dashboard';
import Assessment from '../pages/Assessment';
import Result from '../pages/Result';
import Recommendations from '../pages/Recommendations';
import VoiceLearning from '../pages/VoiceLearning';

const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) return <div className="flex h-screen items-center justify-center" style={{color:'var(--color-text)'}}>Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  
  return children;
};

const AppRoutes = () => {
  return (
    <>
      <TopBar />
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        
        <Route path="/dashboard" element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        } />
        
        <Route path="/assessment" element={
          <ProtectedRoute>
            <Assessment />
          </ProtectedRoute>
        } />
        
        <Route path="/assessment/result/:attemptId" element={
          <ProtectedRoute>
            <Result />
          </ProtectedRoute>
        } />
        <Route path="/recommendations" element={
          <ProtectedRoute>
            <Recommendations />
          </ProtectedRoute>
        } />
        
        <Route path="/voice-learning" element={
          <ProtectedRoute>
            <VoiceLearning />
          </ProtectedRoute>
        } />
      </Routes>
    </>
  );
};

export default AppRoutes;
