import React from 'react';
import { Link } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';
import { useTheme } from '../context/ThemeContext';
import { 
  Sparkles, Globe, Mic, Brain, Award, BookOpen, CheckCircle2, ArrowRight, ShieldCheck, Heart, Sun, Moon 
} from 'lucide-react';

export default function LandingPage() {
  const { t } = useLanguage();
  const { isDark, toggleTheme } = useTheme();

  const supportedLanguages = [
    { name: "English", script: "English", icon: "🇬🇧" },
    { name: "Hindi", script: "हिंदी", icon: "🇮🇳" },
    { name: "Tamil", script: "தமிழ்", icon: "🇮🇳" },
    { name: "Telugu", script: "తెలుగు", icon: "🇮🇳" },
    { name: "Kannada", script: "ಕನ್ನಡ", icon: "🇮🇳" },
    { name: "Malayalam", script: "മലയാളം", icon: "🇮🇳" },
    { name: "Marathi", script: "मराठी", icon: "🇮🇳" },
    { name: "Gujarati", script: "ગુજરાતી", icon: "🇮🇳" },
    { name: "Bengali", script: "বাংলা", icon: "🇮🇳" },
    { name: "Punjabi", script: "ਪੰਜਾਬੀ", icon: "🇮🇳" },
  ];

  const features = [
    {
      icon: Mic,
      title: t('feature1Title'),
      description: t('feature1Desc')
    },
    {
      icon: Brain,
      title: t('feature2Title'),
      description: t('feature2Desc')
    },
    {
      icon: Globe,
      title: t('feature3Title'),
      description: t('feature3Desc')
    },
    {
      icon: Award,
      title: t('feature4Title'),
      description: t('feature4Desc')
    }
  ];

  return (
    <div className="min-h-screen bg-[#FAF9F6] dark:bg-[#121214] relative">
      {/* Public Header */}
      <header className="sticky top-0 z-30 px-4 sm:px-6 py-4 bg-white/80 dark:bg-[#121214]/80 backdrop-blur-md border-b border-gray-200/60 dark:border-zinc-800 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center shadow-lg">
            <Sparkles className="w-4 h-4 text-white" />
          </div>
          <span className="font-extrabold text-gray-900 dark:text-white text-lg tracking-tight">{t('appName')}</span>
        </div>
        <div className="flex items-center gap-2 sm:gap-3">
          {/* Light/Dark Mode Selector — embedded in navbar flow */}
          <button
            onClick={toggleTheme}
            title={isDark ? t('switchLight') : t('switchDark')}
            className="flex items-center gap-1.5 px-2.5 py-1.5 sm:px-3 sm:py-2 rounded-xl border border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-gray-700 dark:text-gray-200 hover:bg-gray-50 dark:hover:bg-zinc-700 transition-all text-xs font-semibold shadow-sm hover:scale-105 active:scale-95"
          >
            {isDark ? (
              <>
                <Sun className="w-3.5 h-3.5 text-yellow-400" />
                <span className="hidden sm:inline text-xs">{t('sidebarLightMode')}</span>
              </>
            ) : (
              <>
                <Moon className="w-3.5 h-3.5 text-indigo-500" />
                <span className="hidden sm:inline text-xs">{t('sidebarDarkMode')}</span>
              </>
            )}
          </button>

          <Link to="/login" className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white text-xs sm:text-sm font-semibold transition-colors px-2 py-1">
            {t('loginBtn')}
          </Link>
          <Link to="/register" className="px-3 py-1.5 sm:px-4 sm:py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs sm:text-sm font-bold transition-all shadow-md shadow-emerald-600/20 whitespace-nowrap">
            {t('getStartedBtn')}
          </Link>
        </div>
      </header>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-24 py-6">
        
        {/* Hero Section */}
        <section className="text-center max-w-4xl mx-auto space-y-8 pt-8">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/80 dark:border-emerald-900/60 text-emerald-700 dark:text-emerald-400 text-xs font-semibold uppercase tracking-wider animate-in fade-in">
            <Sparkles className="w-4 h-4 text-emerald-600" />
            <span>{t('heroBadge')}</span>
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-gray-900 dark:text-white leading-tight">
            {t('learnToReadTitle')}
          </h1>

          <p className="text-lg sm:text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto leading-relaxed">
            {t('learnToReadDesc')}
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Link
              to="/register"
              className="w-full sm:w-auto px-8 py-4 rounded-2xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/25 transition-all flex items-center justify-center gap-2 group"
            >
              {t('startLearningNow')}
              <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </Link>
            <Link
              to="/login"
              className="w-full sm:w-auto px-8 py-4 rounded-2xl bg-white dark:bg-[#1C1C1F] border border-gray-200 dark:border-zinc-800 text-gray-800 dark:text-gray-200 font-semibold text-base hover:bg-gray-50 dark:hover:bg-zinc-800 transition-all text-center"
            >
              {t('existingLearnerLogin')}
            </Link>
          </div>
        </section>

        {/* Features Grid */}
        <section className="space-y-12">
          <div className="text-center space-y-3">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">{t('builtForSuccess')}</h2>
            <p className="text-gray-600 dark:text-gray-400">{t('everythingYouNeed')}</p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feat, idx) => {
              const Icon = feat.icon;
              return (
                <div key={idx} className="claude-card p-6 flex flex-col justify-between space-y-4">
                  <div className="w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-100 dark:border-emerald-900/40 flex items-center justify-center text-emerald-600 dark:text-emerald-400">
                    <Icon className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-2">{feat.title}</h3>
                    <p className="text-sm text-gray-600 dark:text-gray-400 leading-relaxed">{feat.description}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Supported Languages */}
        <section className="claude-card p-8 bg-gradient-to-b from-white to-gray-50/50 dark:from-[#1C1C1F] dark:to-zinc-900/50 space-y-8">
          <div className="text-center space-y-2">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">{t('supportedLanguagesTitle')}</h2>
            <p className="text-sm text-gray-600 dark:text-gray-400">{t('feature3Desc')}</p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-5 gap-4">
            {supportedLanguages.map((lang, i) => (
              <div key={i} className="p-4 rounded-xl bg-white dark:bg-zinc-800/80 border border-gray-200/60 dark:border-zinc-700/60 text-center flex flex-col items-center gap-1 shadow-sm">
                <span className="text-2xl">{lang.icon}</span>
                <span className="font-bold text-sm text-gray-900 dark:text-white">{lang.name}</span>
                <span className="text-xs text-gray-500 dark:text-gray-400">{lang.script}</span>
              </div>
            ))}
          </div>
        </section>

        {/* How It Works */}
        <section className="space-y-12">
          <div className="text-center space-y-3">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">{t('learningPathTitle')}</h2>
            <p className="text-gray-600 dark:text-gray-400">{t('learningPathSubtitle')}</p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="claude-card p-6 text-center space-y-4">
              <div className="w-10 h-10 rounded-full bg-emerald-600 text-white font-bold flex items-center justify-center mx-auto text-lg">1</div>
              <h3 className="text-lg font-bold text-gray-900 dark:text-white">{t('assessment')}</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">{t('evaluateSkillsDesc')}</p>
            </div>
            <div className="claude-card p-6 text-center space-y-4">
              <div className="w-10 h-10 rounded-full bg-emerald-600 text-white font-bold flex items-center justify-center mx-auto text-lg">2</div>
              <h3 className="text-lg font-bold text-gray-900 dark:text-white">{t('learningPathTitle')}</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">{t('adaptiveLessonsDesc')}</p>
            </div>
            <div className="claude-card p-6 text-center space-y-4">
              <div className="w-10 h-10 rounded-full bg-emerald-600 text-white font-bold flex items-center justify-center mx-auto text-lg">3</div>
              <h3 className="text-lg font-bold text-gray-900 dark:text-white">{t('voiceLearning')}</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">{t('voiceEvalDesc')}</p>
            </div>
          </div>
        </section>

      </div>
      <footer className="text-center text-xs text-gray-500 dark:text-gray-600 py-8 border-t border-gray-200 dark:border-zinc-800">
        {t('publicCopyright')}
      </footer>
    </div>
  );
}
