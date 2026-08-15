import React, { useState, useEffect } from 'react';
import { adminService } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import AppLayout from '../layouts/AppLayout';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  ShieldAlert, Users, BookOpen, Plus, CheckCircle2, BarChart2, RefreshCw 
} from 'lucide-react';

export default function AdminPanelPage() {
  const { t } = useLanguage();
  const [stats, setStats] = useState(null);
  const [usersList, setUsersList] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  // New Lesson Form
  const [newLesson, setNewLesson] = useState({
    title: '',
    description: '',
    target_language: 'English',
    category: 'Alphabet',
    level: 'Beginner',
    reading_material: ''
  });
  const [creating, setCreating] = useState(false);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    Promise.all([
      adminService.getStats(),
      adminService.getUsers(),
      adminService.getAnalytics()
    ])
      .then(([sRes, uRes, aRes]) => {
        setStats(sRes.data);
        setUsersList(uRes.data);
        setAnalytics(aRes.data);
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const handleCreateLesson = async (e) => {
    e.preventDefault();
    if (!newLesson.title) return;
    setCreating(true);
    setMsg('');
    try {
      await adminService.createLesson(newLesson);
      setMsg(t('newLessonPublishedMsg'));
      setNewLesson({ title: '', description: '', target_language: 'English', category: 'Alphabet', level: 'Beginner', reading_material: '' });
      // Refresh stats
      const s = await adminService.getStats();
      setStats(s.data);
    } catch (err) {
      setMsg(t('somethingWentWrong'));
    } finally {
      setCreating(false);
    }
  };

  if (loading) {
    return (
      <AppLayout>
        <div className="max-w-6xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-32" />
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="max-w-6xl mx-auto py-6 space-y-8">
        
        {/* Header Banner */}
        <div className="claude-card p-6 border-red-200/80 dark:border-red-950 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-red-100 dark:bg-red-950 text-red-600 dark:text-red-400 flex items-center justify-center font-bold shrink-0">
              <ShieldAlert className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-white">{t('adminTitle')}</h1>
              <p className="text-xs text-gray-500">{t('adminSubtitle')}</p>
            </div>
          </div>
        </div>

        {/* Admin Navigation Tabs */}
        <div className="flex overflow-x-auto gap-2 border-b border-gray-100 dark:border-zinc-800 pb-2">
          {[
            { id: 'overview', label: t('adminOverviewTab') },
            { id: 'users', label: t('adminUsersTab') },
            { id: 'create-lesson', label: t('adminCreateLessonTab') },
            { id: 'analytics', label: t('adminAnalyticsTab') }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold uppercase tracking-wider transition-all ${
                activeTab === tab.id
                  ? 'bg-red-600 text-white shadow-md shadow-red-600/20'
                  : 'bg-gray-100 dark:bg-zinc-800 text-gray-600 dark:text-gray-300 hover:bg-gray-200'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* TAB 1: OVERVIEW */}
        {activeTab === 'overview' && (
          <div className="space-y-6 animate-in fade-in">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="claude-card p-5 text-center">
                <p className="text-xs text-gray-500 font-semibold uppercase">{t('totalUsers')}</p>
                <p className="text-3xl font-black text-gray-900 dark:text-white mt-1">{stats?.total_users || 0}</p>
              </div>
              <div className="claude-card p-5 text-center">
                <p className="text-xs text-gray-500 font-semibold uppercase">{t('totalLessons')}</p>
                <p className="text-3xl font-black text-emerald-600 mt-1">{stats?.total_lessons || 0}</p>
              </div>
              <div className="claude-card p-5 text-center">
                <p className="text-xs text-gray-500 font-semibold uppercase">{t('voiceRecordings')}</p>
                <p className="text-3xl font-black text-teal-600 mt-1">{stats?.total_recordings || 0}</p>
              </div>
              <div className="claude-card p-5 text-center">
                <p className="text-xs text-gray-500 font-semibold uppercase">{t('assessmentsTaken')}</p>
                <p className="text-3xl font-black text-amber-500 mt-1">{stats?.total_assessments || 0}</p>
              </div>
            </div>

            <div className="claude-card p-6 space-y-4">
              <h3 className="text-base font-bold text-gray-900 dark:text-white">{t('activeLanguagesTitle')}</h3>
              <div className="flex flex-wrap gap-2">
                {stats?.active_languages?.map((lang, idx) => (
                  <span key={idx} className="px-3 py-1 rounded-full bg-gray-100 dark:bg-zinc-800 text-xs font-semibold text-gray-700 dark:text-gray-300">
                    {lang}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: USER MANAGEMENT */}
        {activeTab === 'users' && (
          <div className="claude-card p-6 space-y-4 animate-in fade-in">
            <h3 className="text-base font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Users className="w-5 h-5 text-emerald-600" />
              {t('registeredUsersTitle')} ({usersList.length})
            </h3>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-gray-50 dark:bg-zinc-800 text-gray-500 uppercase">
                  <tr>
                    <th className="p-3">{t('learnerName')}</th>
                    <th className="p-3">{t('emailAddress')}</th>
                    <th className="p-3">{t('role')}</th>
                    <th className="p-3">{t('nativeLang')}</th>
                    <th className="p-3">{t('targetLang')}</th>
                    <th className="p-3">{t('level')}</th>
                    <th className="p-3">XP</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 dark:divide-zinc-800">
                  {usersList.map((u) => (
                    <tr key={u.id}>
                      <td className="p-3 font-bold text-gray-900 dark:text-white">{u.full_name}</td>
                      <td className="p-3 text-gray-500">{u.email}</td>
                      <td className="p-3"><span className="px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-700 font-bold">{u.role}</span></td>
                      <td className="p-3">{u.native_language}</td>
                      <td className="p-3">{u.learning_language}</td>
                      <td className="p-3">{u.current_level}</td>
                      <td className="p-3 font-bold text-amber-500">{u.xp} XP</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* TAB 3: CREATE LESSON */}
        {activeTab === 'create-lesson' && (
          <div className="claude-card p-8 space-y-6 animate-in fade-in max-w-2xl mx-auto">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Plus className="w-5 h-5 text-emerald-600" />
              {t('publishLessonTitle')}
            </h3>

            {msg && (
              <div className="p-3 rounded-xl bg-emerald-50 text-emerald-700 text-sm font-semibold">
                {msg}
              </div>
            )}

            <form onSubmit={handleCreateLesson} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase mb-1">{t('lessonTitleLabel')}</label>
                <input
                  type="text"
                  required
                  value={newLesson.title}
                  onChange={(e) => setNewLesson({ ...newLesson, title: e.target.value })}
                  placeholder="e.g. Basic Greetings in English"
                  className="w-full p-3 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase mb-1">{t('targetLanguage')}</label>
                <select
                  value={newLesson.target_language}
                  onChange={(e) => setNewLesson({ ...newLesson, target_language: e.target.value })}
                  className="w-full p-3 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm"
                >
                  {stats?.active_languages?.map(l => <option key={l} value={l}>{l}</option>)}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase mb-1">{t('category')}</label>
                  <select
                    value={newLesson.category}
                    onChange={(e) => setNewLesson({ ...newLesson, category: e.target.value })}
                    className="w-full p-3 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm"
                  >
                    {["Alphabet", "Words", "Sentences", "Reading", "Conversation", "Grammar", "Vocabulary"].map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase mb-1">{t('levelTier')}</label>
                  <select
                    value={newLesson.level}
                    onChange={(e) => setNewLesson({ ...newLesson, level: e.target.value })}
                    className="w-full p-3 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm"
                  >
                    {["Beginner", "Intermediate", "Advanced"].map(lvl => <option key={lvl} value={lvl}>{lvl}</option>)}
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase mb-1">{t('readingPassageContent')}</label>
                <textarea
                  rows={4}
                  value={newLesson.reading_material}
                  onChange={(e) => setNewLesson({ ...newLesson, reading_material: e.target.value })}
                  placeholder="Enter the reading passage..."
                  className="w-full p-3 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm"
                />
              </div>

              <button
                type="submit"
                disabled={creating}
                className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold"
              >
                {creating ? t('publishing') : t('publishLessonBtn')}
              </button>
            </form>
          </div>
        )}

        {/* TAB 4: ANALYTICS */}
        {activeTab === 'analytics' && (
          <div className="claude-card p-6 space-y-4 animate-in fade-in">
            <h3 className="text-base font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <BarChart2 className="w-5 h-5 text-emerald-600" />
              {t('platformAnalyticsSummary')}
            </h3>

            <div className="grid sm:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-gray-50 dark:bg-zinc-800 space-y-2">
                <p className="text-xs text-gray-500 uppercase font-semibold">{t('targetLangDistribution')}</p>
                {analytics?.language_distribution?.map((item, idx) => (
                  <div key={idx} className="flex justify-between text-xs font-medium">
                    <span>{item.language}</span>
                    <span className="font-bold text-emerald-600">{item.count} {t('learnersCountLabel')}</span>
                  </div>
                ))}
              </div>

              <div className="p-4 rounded-xl bg-gray-50 dark:bg-zinc-800 space-y-2">
                <p className="text-xs text-gray-500 uppercase font-semibold">{t('proficiencyDistribution')}</p>
                {analytics?.level_distribution?.map((item, idx) => (
                  <div key={idx} className="flex justify-between text-xs font-medium">
                    <span>{item.level}</span>
                    <span className="font-bold text-teal-600">{item.count} {t('learnersCountLabel')}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
