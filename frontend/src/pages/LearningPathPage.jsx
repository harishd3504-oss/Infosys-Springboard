import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { learningPathService } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import AppLayout from '../layouts/AppLayout';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  CheckCircle2, 
  Circle,
  Play, 
  BookOpen, 
  Route, 
  Sparkles, 
  Award, 
  Target, 
  Clock, 
  Flame, 
  ArrowRight,
  RefreshCw,
  Volume2,
  HelpCircle,
  TrendingUp,
  Check
} from 'lucide-react';

export default function LearningPathPage() {
  const { user } = useAuth();
  const { t, language } = useLanguage();
  const [pathData, setPathData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchLearningPath = async (isManual = false) => {
    if (isManual) setRefreshing(true);
    try {
      const res = await learningPathService.getLearningPath();
      setPathData(res.data);
    } catch (err) {
      console.error("Error fetching personalized learning path:", err);
    } finally {
      setLoading(false);
      if (isManual) {
        setTimeout(() => setRefreshing(false), 300);
      }
    }
  };

  useEffect(() => {
    fetchLearningPath();
  }, [language, user?.learning_language]);

  if (loading) {
    return (
      <AppLayout>
        <div className="max-w-4xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-36" />
        </div>
      </AppLayout>
    );
  }

  const assignedLevel = pathData?.assigned_level || user?.current_level || 'Beginner';
  const assignedLevelLabel = assignedLevel === 'Intermediate'
    ? (t('levelIntermediate') || 'Intermediate')
    : assignedLevel === 'Advanced'
    ? (t('levelAdvanced') || 'Advanced')
    : (t('levelBeginner') || 'Beginner');

  const targetLang = pathData?.target_language || user?.learning_language || 'English';
  const summary = pathData?.progress_summary || {};
  const completedCount = summary.completed_lessons_count || 0;
  const totalCount = summary.total_lessons_count || pathData?.modules?.reduce((acc, m) => acc + (m.lessons?.length || 0), 0) || 1;
  const pct = summary.completion_percentage || Math.round((completedCount / totalCount) * 100);

  const nextLesson = pathData?.next_recommended_lesson;
  const targets = pathData?.today_study_targets || [];
  const schedule = pathData?.recommended_study_schedule || [];

  return (
    <AppLayout>
      <div className="max-w-4xl mx-auto py-6 space-y-8">
        
        {/* Header & Quick Stats */}
        <div className="bg-gradient-to-br from-emerald-600 via-teal-700 to-emerald-900 text-white rounded-3xl p-6 sm:p-8 shadow-xl relative overflow-hidden">
          <div className="absolute -right-12 -top-12 w-48 h-48 bg-white/10 rounded-full blur-2xl pointer-events-none"></div>
          <div className="relative z-10 space-y-4">
            
            {/* Badges */}
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/20 backdrop-blur-md text-xs font-semibold">
                  <Route className="w-3.5 h-3.5 text-emerald-200" />
                  {t('assignedLevel') || 'Assigned Level'}: {assignedLevelLabel}
                </span>
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/40 border border-emerald-300/30 text-xs font-semibold">
                  🌐 {targetLang}
                </span>
              </div>

              <button
                onClick={() => fetchLearningPath(true)}
                className="inline-flex items-center gap-1.5 text-xs bg-white/10 hover:bg-white/20 active:scale-95 px-3 py-1 rounded-full transition-all"
                title="Refresh Learning Journey"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? 'animate-spin' : ''}`} />
                <span>{t('refresh') || 'Sync Live'}</span>
              </button>
            </div>

            {/* Title */}
            <div>
              <h1 className="text-2xl sm:text-3xl font-black tracking-tight">
                {t('personalizedPathTitle') || 'Your Personalized Learning Journey'}
              </h1>
              <p className="text-sm text-emerald-100 mt-1 max-w-xl">
                {t('personalizedPathSubtitle') || 'Curated lessons matched precisely to your verified literacy diagnostic assessment.'}
              </p>
            </div>

            {/* Progress Bar & Metrics */}
            <div className="pt-2 border-t border-white/15 grid sm:grid-cols-3 gap-4 items-center">
              <div className="sm:col-span-2 space-y-1.5">
                <div className="flex justify-between items-center text-xs font-bold">
                  <span>{t('curriculumProgress') || 'Curriculum Progress'}</span>
                  <span>{completedCount} / {totalCount} {t('lessonsCompleted') || 'Lessons Completed'} ({pct}%)</span>
                </div>
                <div className="w-full h-2.5 bg-black/20 rounded-full overflow-hidden p-0.5">
                  <div 
                    className="h-full bg-gradient-to-r from-amber-400 to-emerald-300 rounded-full transition-all duration-500"
                    style={{ width: `${Math.min(100, Math.max(5, pct))}%` }}
                  ></div>
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 text-xs font-bold sm:border-l sm:border-white/15 sm:pl-4">
                <div className="flex items-center gap-1 text-amber-300">
                  <Flame className="w-4 h-4 fill-amber-300" />
                  <span>{user?.streak_days || 0} {t('streakDays') || 'Days'}</span>
                </div>
                <div className="flex items-center gap-1 text-white">
                  <Sparkles className="w-4 h-4 text-amber-300" />
                  <span>{user?.xp || 0} XP</span>
                </div>
              </div>
            </div>

          </div>
        </div>

        {/* Next Recommended Step CTA (If pending lesson exists) */}
        {nextLesson && (
          <div className="p-5 sm:p-6 rounded-2xl bg-gradient-to-r from-emerald-50 to-teal-50 dark:from-emerald-950/40 dark:to-teal-950/20 border border-emerald-200 dark:border-emerald-800/50 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-start gap-3.5">
              <div className="w-11 h-11 rounded-2xl bg-emerald-600 text-white flex items-center justify-center font-bold text-lg shadow-md shadow-emerald-600/30 shrink-0">
                {nextLesson.order_index || 1}
              </div>
              <div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                  🎯 {t('recommendedNextStep') || 'Recommended Next Step'}
                </span>
                <h3 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                  {t(nextLesson.title) || nextLesson.title}
                </h3>
                <p className="text-xs text-slate-600 dark:text-slate-400 mt-0.5">
                  {t(nextLesson.description) || nextLesson.description || `Focus on ${nextLesson.category} in ${targetLang}`}
                </p>
              </div>
            </div>

            <Link
              to={`/lessons/${nextLesson.id}`}
              className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 active:scale-95 text-white font-bold text-xs sm:text-sm shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2 shrink-0"
            >
              <Play className="w-4 h-4 fill-white" />
              <span>{t('startNextLesson') || 'Start Lesson'} (+{nextLesson.xp_reward || 20} XP)</span>
            </Link>
          </div>
        )}

        {/* Dynamic Daily Goals & Adaptive Weekly Schedule */}
        <div className="grid md:grid-cols-2 gap-6">
          
          {/* 1. Dynamic Today's Study Targets */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
              <h3 className="font-bold text-base sm:text-lg text-slate-900 dark:text-white flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
                <span>{t('dailyGoalsTitle') || "Today's Study Targets"}</span>
              </h3>
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400 border border-emerald-200/50">
                {targets.filter(t => t.is_completed).length} / {targets.length} {t('completed') || 'Done'}
              </span>
            </div>

            <div className="space-y-3">
              {targets.map((tgt, idx) => (
                <div 
                  key={tgt.id || idx}
                  className={`p-3.5 rounded-xl border transition-all flex items-center justify-between gap-3 ${
                    tgt.is_completed
                      ? 'bg-emerald-50/60 dark:bg-emerald-950/20 border-emerald-200/80 dark:border-emerald-900/40'
                      : 'bg-slate-50 dark:bg-slate-900/50 border-slate-200/80 dark:border-slate-800'
                  }`}
                >
                  <div className="flex items-start gap-3 min-w-0">
                    <div className="mt-0.5 shrink-0">
                      {tgt.is_completed ? (
                        <div className="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center">
                          <Check className="w-3.5 h-3.5 stroke-[3]" />
                        </div>
                      ) : (
                        <Circle className="w-5 h-5 text-slate-400 dark:text-slate-600" />
                      )}
                    </div>
                    <div className="min-w-0">
                      <p className={`text-sm font-bold truncate ${
                        tgt.is_completed 
                          ? 'line-through text-slate-500 dark:text-slate-400' 
                          : 'text-slate-900 dark:text-white'
                      }`}>
                        {tgt.title}
                      </p>
                      <p className="text-xs text-slate-500 dark:text-slate-400 truncate mt-0.5">
                        {tgt.description}
                      </p>
                    </div>
                  </div>

                  <div className="shrink-0 flex items-center gap-2">
                    <span className="text-[11px] font-bold px-2 py-0.5 rounded-md bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-400 border border-amber-200/50">
                      +{tgt.xp_reward || 20} XP
                    </span>
                    {tgt.action_url && !tgt.is_completed && (
                      <Link
                        to={tgt.action_url}
                        className="px-2.5 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-sm transition-all"
                      >
                        {tgt.action_text || 'Start'}
                      </Link>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          {/* 2. Dynamic Recommended Study Schedule */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
              <h3 className="font-bold text-base sm:text-lg text-slate-900 dark:text-white flex items-center gap-2">
                <Award className="w-5 h-5 text-amber-500" />
                <span>{t('weeklyScheduleTitle') || 'Recommended Study Schedule'}</span>
              </h3>
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">
                {targetLang} • {assignedLevelLabel}
              </span>
            </div>

            <div className="space-y-3">
              {schedule.map((item, sIdx) => (
                <div 
                  key={sIdx}
                  className={`p-3.5 rounded-xl border transition-all ${
                    item.is_active_today
                      ? 'bg-emerald-50/70 dark:bg-emerald-950/30 border-emerald-300 dark:border-emerald-700 ring-1 ring-emerald-500/30'
                      : 'bg-slate-50 dark:bg-slate-900/40 border-slate-200/80 dark:border-slate-800'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <span className="text-xs font-bold text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
                      <Clock className="w-3.5 h-3.5 text-slate-400" />
                      {t(item.days_key) || item.days}
                    </span>
                    {item.is_active_today && (
                      <span className="inline-flex items-center gap-1 text-[10px] font-extrabold uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-600 text-white shadow-xs animate-pulse">
                        ● {t('activeToday') || 'Active Today'}
                      </span>
                    )}
                  </div>
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                    {t(item.topic_key) || item.topic}
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                    {item.focus}
                  </p>
                </div>
              ))}
            </div>
          </div>

        </div>

        {/* Modules Timeline */}
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
              <BookOpen className="w-5 h-5 text-emerald-600" />
              <span>{t('learningModules') || 'Curriculum Modules'}</span>
            </h2>
            <span className="text-xs text-slate-500 dark:text-slate-400">
              {pathData?.modules?.length || 0} {t('modules') || 'Modules'}
            </span>
          </div>

          <div className="space-y-6">
            {pathData?.modules?.map((mod, modIdx) => (
              <div 
                key={modIdx} 
                className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6"
              >
                {/* Module Header */}
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-4">
                  <div className="flex items-center gap-3.5">
                    <div className="w-10 h-10 rounded-2xl bg-emerald-600 text-white font-black flex items-center justify-center text-base shadow-md shadow-emerald-600/20 shrink-0">
                      {modIdx + 1}
                    </div>
                    <div>
                      <h3 className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white">
                        {t(mod.title) || mod.title}
                      </h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                        {t(mod.description) || mod.description}
                      </p>
                    </div>
                  </div>
                  <span className="text-xs px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-bold shrink-0">
                    {t(`cat${mod.category}`) || t(mod.category) || mod.category}
                  </span>
                </div>

                {/* Lesson Nodes Grid */}
                <div className="grid sm:grid-cols-2 gap-4">
                  {mod.lessons?.map((les, lesIdx) => (
                    <div
                      key={les.id || lesIdx}
                      className={`p-4 rounded-xl border transition-all flex items-center justify-between gap-3 ${
                        les.is_completed
                          ? 'bg-emerald-50/70 dark:bg-emerald-950/30 border-emerald-200 dark:border-emerald-900/40 shadow-xs'
                          : 'bg-slate-50 dark:bg-slate-900/60 border-slate-200 dark:border-slate-800'
                      }`}
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                          les.is_completed
                            ? 'bg-emerald-600 text-white shadow-xs'
                            : 'bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300'
                        }`}>
                          {les.is_completed ? <Check className="w-4 h-4 stroke-[3]" /> : (les.order_index || lesIdx + 1)}
                        </div>
                        <div className="min-w-0">
                          <h4 className="font-bold text-sm text-slate-900 dark:text-white truncate">
                            {t(les.title) || les.title}
                          </h4>
                          <span className="text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1">
                            +{les.xp_reward || 20} XP
                            {les.is_completed && <span className="text-slate-400">• Completed</span>}
                          </span>
                        </div>
                      </div>

                      <Link
                        to={`/lessons/${les.id}`}
                        className={`px-3.5 py-1.5 rounded-xl font-bold text-xs transition-all flex items-center gap-1.5 shrink-0 active:scale-95 ${
                          les.is_completed
                            ? 'bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 border border-slate-300 dark:border-slate-700'
                            : 'bg-emerald-600 hover:bg-emerald-700 text-white shadow-sm shadow-emerald-600/20'
                        }`}
                      >
                        <Play className={`w-3.5 h-3.5 ${les.is_completed ? 'text-slate-600 dark:text-slate-300' : 'fill-white'}`} />
                        <span>{les.is_completed ? (t('reviewLessonBtn') || 'Review') : (t('startLessonBtn') || 'Start')}</span>
                      </Link>
                    </div>
                  ))}
                </div>

              </div>
            ))}
          </div>
        </div>

      </div>
    </AppLayout>
  );
}
