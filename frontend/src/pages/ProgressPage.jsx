import React, { useState, useEffect } from 'react';
import { progressService } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import AppLayout from '../layouts/AppLayout';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, LineChart, Line 
} from 'recharts';
import { BarChart2, Flame, Trophy } from 'lucide-react';

export default function ProgressPage() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    progressService.getProgress()
      .then(res => setData(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) {
    return (
      <AppLayout>
        <div className="max-w-5xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-40" />
        </div>
      </AppLayout>
    );
  }

  const translatedSkillBreakdown = data.skill_breakdown?.map(item => {
    let label = item.skill;
    if (item.skill === 'Reading') label = t('skillReading');
    else if (item.skill === 'Writing') label = t('skillWriting');
    else if (item.skill === 'Vocabulary') label = t('skillVocabulary');
    else if (item.skill === 'Listening') label = t('skillListening');
    else if (item.skill === 'Speaking') label = t('skillSpeaking');
    return { ...item, skill: label };
  }) || [];

  return (
    <AppLayout>
      <div className="max-w-5xl mx-auto py-6 space-y-8">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {t('analyticsTitle') || 'Learning Analytics & Progress'}
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            {t('analyticsSubtitle') || 'Track your daily study activity, skill proficiencies, and milestone achievements.'}
          </p>
        </div>

        {/* Top Summary Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-5 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm text-center">
            <p className="text-xs text-slate-500 font-semibold uppercase">{t('lessonsCompleted')}</p>
            <p className="text-3xl font-black text-emerald-600 dark:text-emerald-400 mt-1">{data.lessons_completed}</p>
          </div>
          <div className="p-5 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm text-center">
            <p className="text-xs text-slate-500 font-semibold uppercase">{t('quizzesAttempted')}</p>
            <p className="text-3xl font-black text-teal-600 dark:text-teal-400 mt-1">{data.quizzes_taken}</p>
          </div>
          <div className="p-5 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm text-center">
            <p className="text-xs text-slate-500 font-semibold uppercase">{t('avgSpeakingScore')}</p>
            <p className="text-3xl font-black text-emerald-600 dark:text-emerald-400 mt-1">{data.avg_speaking_score}%</p>
          </div>
          <div className="p-5 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm text-center">
            <p className="text-xs text-slate-500 font-semibold uppercase">{t('totalXP')}</p>
            <p className="text-3xl font-black text-amber-500 mt-1">{data.xp}</p>
          </div>
        </div>

        {/* Recharts Analytics Charts */}
        <div className="grid md:grid-cols-2 gap-6">
          
          {/* Skill Breakdown Bar Chart */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <BarChart2 className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('skillBreakdownTitle')}
            </h3>

            <div className="h-64 w-full pt-4">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={translatedSkillBreakdown}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="skill" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="score" fill="#10b981" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Weekly Activity Line Chart */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Flame className="w-5 h-5 text-amber-500" />
              {t('weeklyActivityTrend')}
            </h3>

            <div className="h-64 w-full pt-4">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.weekly_trend}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="xp" stroke="#f59e0b" strokeWidth={3} dot={{ r: 5 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

        </div>

        {/* Full Achievements & Badges Grid */}
        <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Trophy className="w-5 h-5 text-amber-500" />
            {t('platformAchievements')}
          </h3>

          <div className="grid sm:grid-cols-3 md:grid-cols-5 gap-4">
            {data.achievements?.map((ach) => (
              <div
                key={ach.id}
                className={`p-4 rounded-xl border text-center space-y-2 transition-all ${
                  ach.is_unlocked
                    ? 'bg-amber-50/60 dark:bg-amber-950/30 border-amber-200/80 dark:border-amber-900/40'
                    : 'bg-slate-50 dark:bg-slate-900/40 border-slate-200 dark:border-slate-800 opacity-60 grayscale'
                }`}
              >
                <span className="text-3xl block">{ach.icon}</span>
                <h4 className="font-bold text-xs text-slate-900 dark:text-white">
                  {t(`badge_${ach.code}_name`) || t(ach.name) || ach.name}
                </h4>
                <p className="text-[10px] text-slate-500 dark:text-slate-400 line-clamp-2">
                  {t(`badge_${ach.code}_desc`) || t(ach.description) || ach.description}
                </p>
                <span className="text-[10px] font-bold text-amber-600 dark:text-amber-400 block">+{ach.xp_reward} XP</span>
              </div>
            ))}
          </div>
        </div>

      </div>
    </AppLayout>
  );
}
