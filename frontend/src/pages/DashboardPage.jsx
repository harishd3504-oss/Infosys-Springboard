import React, { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { progressService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import StatCard from '../components/StatCard';
import SkeletonLoader from '../components/SkeletonLoader';
import { useLanguage } from '../context/LanguageContext';
import { 
  BookOpen, Flame, Award, ArrowRight, Play, Sparkles, Clock, Trophy, Globe, ChevronDown, Check
} from 'lucide-react';

const SUPPORTED_LANGUAGES = [
  { id: 'English', name: 'English', script: 'English', flag: '🇬🇧' },
  { id: 'Hindi', name: 'Hindi', script: 'हिंदी', flag: '🇮🇳' },
  { id: 'Tamil', name: 'Tamil', script: 'தமிழ்', flag: '🇮🇳' },
  { id: 'Telugu', name: 'Telugu', script: 'తెలుగు', flag: '🇮🇳' },
  { id: 'Kannada', name: 'Kannada', script: 'ಕನ್ನಡ', flag: '🇮🇳' },
  { id: 'Malayalam', name: 'Malayalam', script: 'മലയാളം', flag: '🇮🇳' },
  { id: 'Marathi', name: 'Marathi', script: 'मराठी', flag: '🇮🇳' },
  { id: 'Gujarati', name: 'Gujarati', script: 'ગુજરાતી', flag: '🇮🇳' },
  { id: 'Bengali', name: 'Bengali', script: 'বাংলা', flag: '🇮🇳' },
  { id: 'Punjabi', name: 'Punjabi', script: 'ਪੰਜਾਬੀ', flag: '🇮🇳' },
];

export default function DashboardPage() {
  const { user, updateLanguage } = useAuth();
  const { t, language, changeLanguage } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showDashLangMenu, setShowDashLangMenu] = useState(false);
  const dashLangRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (dashLangRef.current && !dashLangRef.current.contains(e.target)) {
        setShowDashLangMenu(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleDashChangeLanguage = async (newLang) => {
    changeLanguage(newLang);
    if (updateLanguage) {
      try {
        await updateLanguage(newLang);
      } catch (err) {
        console.warn("Language sync failed", err);
      }
    }
    setShowDashLangMenu(false);
  };

  useEffect(() => {
    setLoading(true);
    const activeLang = language || user?.learning_language || 'English';
    progressService.getDashboard(activeLang)
      .then(res => setData(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [language, user?.learning_language]);

  const activeLangId = language || user?.learning_language || 'English';
  const currentLangObj = SUPPORTED_LANGUAGES.find(l => l.id === activeLangId) || SUPPORTED_LANGUAGES[0];

  if (loading) {
    return (
      <AppLayout>
        <div className="max-w-6xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={4} height="h-28" />
        </div>
      </AppLayout>
    );
  }

  const continueLesson = data?.continue_lesson;
  const recommendedLesson = data?.recommended_lesson;
  const isAllCompleted = data?.all_completed || (!continueLesson && data?.completed_lessons_count > 0);

  const currentLevelLabel = (data?.current_level || user?.current_level) === 'Intermediate'
    ? t('levelIntermediate')
    : (data?.current_level || user?.current_level) === 'Advanced'
    ? t('levelAdvanced')
    : t('levelBeginner');

  return (
    <AppLayout>
      <div className="max-w-6xl mx-auto py-6 space-y-8">
        
        {/* Welcome Banner */}
        <div className="p-6 sm:p-8 bg-gradient-to-r from-emerald-800 via-emerald-700 to-teal-800 text-white rounded-3xl relative overflow-hidden shadow-xl">
          <div className="relative z-10 max-w-2xl space-y-4">
            <div className="flex items-center gap-2.5 flex-wrap">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 backdrop-blur-md text-xs font-medium text-emerald-100">
                <Sparkles className="w-3.5 h-3.5" />
                <span>{t('level')}: {currentLevelLabel}</span>
              </div>

              {/* Dashboard Language Selector (Synchronized with Global Language State) */}
              <div className="relative inline-block" ref={dashLangRef}>
                <button
                  type="button"
                  onClick={() => setShowDashLangMenu(!showDashLangMenu)}
                  className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/20 hover:bg-white/30 backdrop-blur-md text-xs font-bold text-white border border-white/25 transition-all shadow-sm active:scale-95"
                  title="Switch Active Language"
                >
                  <Globe className="w-3.5 h-3.5" />
                  <span>{currentLangObj.flag} {currentLangObj.script} ({currentLangObj.name})</span>
                  <ChevronDown className="w-3 h-3 opacity-80" />
                </button>

                {showDashLangMenu && (
                  <div className="absolute left-0 mt-2 w-56 rounded-2xl shadow-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 p-2 text-xs z-50 text-slate-800 dark:text-slate-100 max-h-72 overflow-y-auto animate-in fade-in">
                    <div className="px-2.5 py-1 font-bold text-[11px] text-slate-400 border-b border-slate-100 dark:border-slate-800 mb-1">
                      {t('languageSwitcherTitle') || 'Select Language'}
                    </div>
                    {SUPPORTED_LANGUAGES.map((lang) => {
                      const isSelected = activeLangId === lang.id;
                      return (
                        <button
                          key={lang.id}
                          type="button"
                          onClick={() => handleDashChangeLanguage(lang.id)}
                          className={`w-full text-left px-3 py-2 rounded-xl flex items-center justify-between transition-colors ${
                            isSelected
                              ? 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold'
                              : 'hover:bg-slate-100 dark:hover:bg-slate-800 opacity-90'
                          }`}
                        >
                          <div className="flex items-center gap-2">
                            <span>{lang.flag}</span>
                            <span>{lang.script} ({lang.name})</span>
                          </div>
                          {isSelected && <Check className="w-3.5 h-3.5 text-emerald-500" />}
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>

            <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
              {t('welcomeBack')}, {user?.full_name || t('learnerProfile')}!
            </h1>
            <p className="text-emerald-100 text-sm leading-relaxed">
              {t('youAreLearning')} <strong>{currentLangObj.name} ({currentLangObj.script})</strong>. {t('keepMomentum')}
            </p>
          </div>
        </div>

        {/* Gamification Metric Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard
            icon={Flame}
            label={t('streak')}
            value={`${data?.streak_days ?? user?.streak_days ?? 0} ${t('days')}`}
            subtext={t('consistentLearner')}
            color="amber"
          />
          <StatCard
            icon={Award}
            label={t('totalXP')}
            value={`${data?.xp ?? user?.xp ?? 0} XP`}
            subtext={t('keepPracticing')}
            color="emerald"
          />
          <StatCard
            icon={BookOpen}
            label={t('level')}
            value={currentLevelLabel}
            subtext={`${currentLevelLabel} ${t('curriculum') || 'Curriculum'}`}
            color="teal"
          />
          <StatCard
            icon={Trophy}
            label={t('badgesUnlocked')}
            value={`${data?.badges?.length ?? 0} ${t('achievements')}`}
            subtext={t('milestonesAchieved')}
            color="amber"
          />
        </div>

        {/* Continue Learning & Recommended Lesson */}
        <div className="grid md:grid-cols-2 gap-6">
          
          {/* Continue Learning / Course Completed Card */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400 uppercase tracking-wider">
                {isAllCompleted ? t('completed') : t('continueLesson')}
              </span>
              <Clock className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
            </div>

            {isAllCompleted ? (
              <div className="space-y-3">
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 text-xs font-bold">
                  ✓ {t('courseCompleted') || 'Course Completed'}
                </div>
                <h3 className="text-xl font-bold text-slate-900 dark:text-white">
                  {t('allLessonsCompletedTitle') || 'All Lessons Completed!'}
                </h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 line-clamp-2">
                  {t('allLessonsCompletedDesc') || 'You have successfully finished all lessons in this course. You can review any lesson anytime or practice speaking.'}
                </p>
                <div className="flex items-center gap-2 pt-2">
                  <Link
                    to="/lessons"
                    className="px-6 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-900 text-white font-semibold text-sm shadow-md transition-all flex items-center gap-2 active:scale-95"
                  >
                    <BookOpen className="w-4 h-4" />
                    {t('reviewLessonsBtn') || 'Review Lessons'}
                  </Link>
                  <Link
                    to="/voice-practice"
                    className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-md transition-all flex items-center gap-2 active:scale-95"
                  >
                    {t('practiceVoiceBtn') || 'Practice Speaking'}
                  </Link>
                </div>
              </div>
            ) : continueLesson ? (
              <div className="space-y-3">
                <h3 className="text-xl font-bold text-slate-900 dark:text-white">
                  {continueLesson.title}
                </h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 line-clamp-2">
                  {continueLesson.description}
                </p>
                <div className="flex items-center gap-2 pt-2">
                  <Link
                    to={`/lessons/${continueLesson.id}`}
                    className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-md shadow-emerald-600/20 transition-all flex items-center gap-2 active:scale-95"
                  >
                    <Play className="w-4 h-4 fill-white" />
                    {t('resumeLesson')}
                  </Link>
                </div>
              </div>
            ) : (
              <p className="text-sm text-slate-500">{t('allLessonsCompleted')}</p>
            )}
          </div>

          {/* Recommended Next Lesson Card */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-teal-600 dark:text-teal-400 uppercase tracking-wider">
                {t('recommendedForYou')}
              </span>
              <Sparkles className="w-4 h-4 text-teal-600 dark:text-teal-400" />
            </div>

            {recommendedLesson ? (
              <div className="space-y-3">
                <h3 className="text-xl font-bold text-slate-900 dark:text-white">
                  {recommendedLesson.title}
                </h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 line-clamp-2">
                  {recommendedLesson.description}
                </p>
                <div className="flex items-center gap-2 pt-2">
                  <Link
                    to={`/lessons/${recommendedLesson.id}`}
                    className="px-6 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-semibold text-sm shadow-md shadow-teal-600/20 transition-all flex items-center gap-2 active:scale-95"
                  >
                    {t('startLearning')}
                    <ArrowRight className="w-4 h-4" />
                  </Link>
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                <h3 className="text-xl font-bold text-slate-900 dark:text-white">
                  {t('exploreLearningPath')}
                </h3>
                <p className="text-sm text-slate-600 dark:text-slate-400">
                  {t('personalizedPathSubtitle')}
                </p>
                <div className="pt-2">
                  <Link
                    to="/learning-path"
                    className="px-6 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-semibold text-sm shadow-md transition-all flex items-center gap-2 inline-flex active:scale-95"
                  >
                    {t('exploreLearningPath')}
                    <ArrowRight className="w-4 h-4" />
                  </Link>
                </div>
              </div>
            )}
          </div>

        </div>

        {/* Badges Grid & Recent Activity */}
        <div className="grid md:grid-cols-3 gap-6">
          
          {/* Badges Grid */}
          <div className="md:col-span-2 p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Trophy className="w-5 h-5 text-amber-500" />
              {t('achievements')}
            </h3>

            <div className="grid sm:grid-cols-3 gap-3">
              {data?.badges && data.badges.length > 0 ? (
                data.badges.map((b, i) => (
                  <div key={i} className="p-4 rounded-xl bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200/80 dark:border-amber-900/40 text-center space-y-1">
                    <span className="text-3xl">{b.icon}</span>
                    <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                      {t(`badge_${b.code}_name`) || t(b.name) || b.name}
                    </h4>
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      {t(`badge_${b.code}_desc`) || t(b.description) || b.description}
                    </p>
                  </div>
                ))
              ) : (
                <div className="p-4 rounded-xl bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200/80 dark:border-amber-900/40 text-center space-y-1">
                  <span className="text-3xl">🌱</span>
                  <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                    {t('badge_FIRST_LESSON_name') || t('First Steps')}
                  </h4>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    {t('badge_FIRST_LESSON_desc') || t('badgeFirstStepsDesc')}
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Recent Activity Logs */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Clock className="w-5 h-5 text-slate-500" />
              {t('recentActivity')}
            </h3>

            <div className="space-y-3">
              {data?.recent_activity?.length > 0 ? (
                data.recent_activity.map((act, i) => (
                  <div key={i} className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 text-xs border border-slate-100 dark:border-slate-800">
                    <div>
                      <p className="font-semibold text-slate-900 dark:text-white">{act.title}</p>
                      <p className="text-slate-500">{act.date}</p>
                    </div>
                    <span className="font-bold text-emerald-600 dark:text-emerald-400">{act.xp}</span>
                  </div>
                ))
              ) : (
                <p className="text-xs text-slate-500 py-4 text-center">{t('noRecentActivity')}</p>
              )}
            </div>
          </div>

        </div>

      </div>
    </AppLayout>
  );
}
