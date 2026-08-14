import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { BookOpen, ArrowRight, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const Recommendations = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const { logout } = useAuth();

  useEffect(() => {
    const fetchRecommendations = async () => {
      try {
        const res = await api.get('/lessons/recommendations');
        setData(res.data);
      } catch (err) {
        console.error('Failed to fetch recommendations', err);
      } finally {
        setLoading(false);
      }
    };
    fetchRecommendations();
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (loading) return <div className="flex h-screen items-center justify-center text-white">Loading recommendations...</div>;

  return (
    <div className="min-h-screen bg-background text-gray-100 flex">
      {/* Sidebar */}
      <aside className="w-64 border-r border-white/5 bg-surface/30 p-6 hidden md:flex flex-col">
        <div className="flex items-center gap-3 mb-10 text-primary">
          <BookOpen className="w-8 h-8" />
          <span className="font-bold text-xl text-white">NeoLearn</span>
        </div>
        
        <nav className="flex-1 space-y-4">
          <a href="/dashboard" className="flex items-center gap-3 text-gray-400 hover:text-white p-3 rounded-lg transition-colors">
            <BookOpen className="w-5 h-5" /> Dashboard
          </a>
          <a href="/recommendations" className="flex items-center gap-3 text-primary bg-primary/10 p-3 rounded-lg font-medium">
            <User className="w-5 h-5" /> AI Recommendations
          </a>
        </nav>

        <button onClick={handleLogout} className="flex items-center gap-3 text-error hover:text-red-400 p-3 mt-auto transition-colors">
          Logout
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8 md:p-12 overflow-y-auto">
        <header className="mb-10">
          <h1 className="text-3xl font-bold text-white mb-2">AI-Powered Recommendations</h1>
          <p className="text-gray-400">
            Based on your proficiency level ({data?.proficiency}), we recommend the following {data?.difficulty_target} lessons.
          </p>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {data?.recommendations && data.recommendations.length > 0 ? (
            data.recommendations.map(lesson => (
              <div key={lesson.id} className="card flex flex-col justify-between">
                <div>
                  <div className="flex justify-between items-start mb-2">
                    <h2 className="text-xl font-bold text-white">{lesson.title}</h2>
                    <span className="text-xs bg-primary/20 text-primary px-2 py-1 rounded">
                      {lesson.difficulty_level}
                    </span>
                  </div>
                  <p className="text-gray-400 text-sm mb-4">{lesson.content.substring(0, 100)}...</p>
                </div>
                
                <div className="flex justify-between items-center mt-4">
                  {lesson.status === 'completed' ? (
                    <span className="text-success text-sm font-medium">✓ Completed</span>
                  ) : (
                    <button 
                      onClick={() => navigate(`/voice-learning?lessonId=${lesson.id}`)}
                      className="text-primary hover:text-indigo-400 font-medium text-sm flex items-center gap-1"
                    >
                      Start Lesson <ArrowRight className="w-4 h-4" />
                    </button>
                  )}
                </div>
              </div>
            ))
          ) : (
            <div className="text-gray-500 col-span-2">No recommendations available at this time. Take an assessment first!</div>
          )}
        </div>
      </main>
    </div>
  );
};

export default Recommendations;
