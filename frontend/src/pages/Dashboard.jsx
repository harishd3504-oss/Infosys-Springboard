import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import api from '../services/api';
import { LogOut, BookOpen, User, Activity, Award, Calendar } from 'lucide-react';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await api.get('/dashboard');
        setData(res.data);
      } catch (err) {
        console.error('Failed to fetch dashboard data', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (loading) return (
    <div className="flex h-screen items-center justify-center" style={{ color: 'var(--color-text)' }}>
      {t('loading')}
    </div>
  );

  const navLinkStyle = {
    color: 'var(--color-text-muted)',
    display: 'flex',
    alignItems: 'center',
    gap: '0.75rem',
    padding: '0.75rem',
    borderRadius: '0.5rem',
    transition: 'color 0.2s',
    textDecoration: 'none',
  };

  return (
    <div className="min-h-screen flex" style={{ backgroundColor: 'var(--color-bg)', color: 'var(--color-text)' }}>
      {/* Sidebar */}
      <aside className="w-64 border-r p-6 hidden md:flex flex-col" style={{ borderColor: 'var(--color-border)', backgroundColor: 'var(--color-sidebar)' }}>
        <div className="flex items-center gap-3 mb-10 text-primary">
          <BookOpen className="w-8 h-8" />
          <span className="font-bold text-xl" style={{ color: 'var(--color-text)' }}>{t('appName')}</span>
        </div>
        
        <nav className="flex-1 space-y-2">
          <a href="#" className="flex items-center gap-3 text-primary bg-primary/10 p-3 rounded-lg font-medium">
            <Activity className="w-5 h-5" /> {t('dashboard')}
          </a>
          <a href="/assessment" style={navLinkStyle} onMouseEnter={e => e.currentTarget.style.color = 'var(--color-text)'} onMouseLeave={e => e.currentTarget.style.color = 'var(--color-text-muted)'}>
            <BookOpen className="w-5 h-5" /> {t('assessment')}
          </a>
          <a href="/recommendations" style={navLinkStyle} onMouseEnter={e => e.currentTarget.style.color = 'var(--color-text)'} onMouseLeave={e => e.currentTarget.style.color = 'var(--color-text-muted)'}>
            <User className="w-5 h-5" /> {t('aiRecommendations')}
          </a>
          <a href="/recommendations" style={navLinkStyle} onMouseEnter={e => e.currentTarget.style.color = 'var(--color-text)'} onMouseLeave={e => e.currentTarget.style.color = 'var(--color-text-muted)'}>
            <Award className="w-5 h-5" /> {t('voiceLearning')}
          </a>
        </nav>

        <button onClick={handleLogout} className="flex items-center gap-3 text-red-400 hover:text-red-300 p-3 mt-auto transition-colors">
          <LogOut className="w-5 h-5" /> {t('logout')}
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8 md:p-12 overflow-y-auto">
        <header className="flex justify-between items-center mb-10">
          <div>
            <h1 className="text-3xl font-bold mb-2" style={{ color: 'var(--color-text)' }}>
              {t('welcomeBack2')}, {data?.user?.fullName}!
            </h1>
            <p style={{ color: 'var(--color-text-muted)' }}>{t('dashboardSubtitle')}</p>
          </div>
          <div className="md:hidden">
            <button onClick={handleLogout} className="text-red-400"><LogOut /></button>
          </div>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
          <div className="card">
            <div className="flex items-start justify-between mb-4">
              <div>
                <p className="text-sm" style={{ color: 'var(--color-text-muted)' }}>{t('assessmentsCount')}</p>
                <h3 className="text-2xl font-bold mt-1" style={{ color: 'var(--color-text)' }}>{data?.assessmentsCompleted || 0}</h3>
              </div>
              <div className="p-3 bg-primary/20 rounded-lg text-primary"><BookOpen className="w-5 h-5"/></div>
            </div>
          </div>
          
          <div className="card">
            <div className="flex items-start justify-between mb-4">
              <div>
                <p className="text-sm" style={{ color: 'var(--color-text-muted)' }}>{t('latestScore')}</p>
                <h3 className="text-2xl font-bold mt-1" style={{ color: 'var(--color-text)' }}>
                  {data?.latestAssessment ? `${data.latestAssessment.percentage}%` : 'N/A'}
                </h3>
              </div>
              <div className="p-3 bg-secondary/20 rounded-lg text-secondary"><Activity className="w-5 h-5"/></div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-start justify-between mb-4">
              <div>
                <p className="text-sm" style={{ color: 'var(--color-text-muted)' }}>{t('proficiencyLevel')}</p>
                <h3 className="text-2xl font-bold mt-1" style={{ color: 'var(--color-text)' }}>
                  {data?.latestAssessment ? data.latestAssessment.proficiencyLevel : 'N/A'}
                </h3>
              </div>
              <div className="p-3 bg-green-500/20 rounded-lg text-green-400"><Award className="w-5 h-5"/></div>
            </div>
          </div>
        </div>

        {/* Quick Actions & Recent */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="card">
            <h2 className="text-xl font-semibold mb-4" style={{ color: 'var(--color-text)' }}>{t('quickActions')}</h2>
            <div className="space-y-4">
              <button 
                onClick={() => navigate('/assessment')}
                className="w-full flex items-center justify-between p-4 rounded-xl transition-all group border"
                style={{ backgroundColor: 'var(--color-input-bg)', borderColor: 'var(--color-border)' }}
              >
                <div className="flex items-center gap-4">
                  <div className="p-2 bg-primary/20 text-primary rounded-lg group-hover:scale-110 transition-transform">
                    <BookOpen className="w-5 h-5" />
                  </div>
                  <div className="text-left">
                    <h4 className="font-medium" style={{ color: 'var(--color-text)' }}>{t('takeAssessment')}</h4>
                    <p className="text-xs" style={{ color: 'var(--color-text-muted)' }}>{t('testSkills')}</p>
                  </div>
                </div>
                <div className="text-primary">→</div>
              </button>
            </div>
          </div>

          <div className="card">
            <h2 className="text-xl font-semibold mb-4" style={{ color: 'var(--color-text)' }}>{t('recentAssessment')}</h2>
            {data?.latestAssessment ? (
              <div className="p-4 rounded-xl border" style={{ backgroundColor: 'var(--color-input-bg)', borderColor: 'var(--color-border)' }}>
                <div className="flex justify-between items-center mb-3">
                  <h4 className="font-medium" style={{ color: 'var(--color-text)' }}>{data.latestAssessment.title}</h4>
                  <span className="text-xs flex items-center gap-1" style={{ color: 'var(--color-text-muted)' }}>
                    <Calendar className="w-3 h-3" />
                    {new Date(data.latestAssessment.completed_at).toLocaleDateString()}
                  </span>
                </div>
                <div className="flex justify-between items-end">
                  <div>
                    <p className="text-2xl font-bold text-primary">
                      {data.latestAssessment.score} <span className="text-sm font-normal" style={{ color: 'var(--color-text-muted)' }}>/ {data.latestAssessment.total_marks}</span>
                    </p>
                  </div>
                  <button onClick={() => navigate(`/assessment/result/${data.latestAssessment.id}`)} className="text-sm text-secondary hover:underline">
                    {t('viewDetails')}
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-center p-8" style={{ color: 'var(--color-text-muted)' }}>
                <p>{t('noAssessments')}</p>
              </div>
            )}
          </div>
        </div>

        {/* Achievements Section */}
        <div className="mt-8">
          <div className="card">
            <h2 className="text-xl font-semibold mb-4 flex items-center gap-2" style={{ color: 'var(--color-text)' }}>
              <Award className="w-5 h-5 text-yellow-400" /> {t('achievements')}
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
              {data?.achievements && data.achievements.length > 0 ? (
                data.achievements.map((badge, index) => (
                  <div key={index} className="p-4 border border-yellow-500/30 rounded-xl text-center" style={{ backgroundColor: 'var(--color-input-bg)' }}>
                    <div className="mx-auto w-12 h-12 bg-yellow-400/20 rounded-full flex items-center justify-center mb-3">
                      <Award className="w-6 h-6 text-yellow-400" />
                    </div>
                    <h4 className="font-bold text-sm" style={{ color: 'var(--color-text)' }}>{badge.badge_name}</h4>
                    <p className="text-xs mt-1" style={{ color: 'var(--color-text-muted)' }}>{badge.description}</p>
                    <p className="text-xs mt-3" style={{ color: 'var(--color-text-muted)' }}>{new Date(badge.earned_at).toLocaleDateString()}</p>
                  </div>
                ))
              ) : (
                <div className="col-span-4 p-4 text-center" style={{ color: 'var(--color-text-muted)' }}>
                  <p>{t('noAchievements')}</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default Dashboard;
