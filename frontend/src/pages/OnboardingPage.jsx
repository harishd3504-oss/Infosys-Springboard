import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import AppLayout from '../layouts/AppLayout';
import { Sparkles, Globe, ArrowRight, CheckCircle2, BookOpen, Mic, Brain, Layers, ShieldCheck, Compass } from 'lucide-react';

export default function OnboardingPage() {
  const { user, updateLanguage, updateLevel, markOnboarded } = useAuth();
  const { t, changeLanguage, lockLanguage } = useLanguage();
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [selectedLang, setSelectedLang] = useState(user?.learning_language || 'English');
  const [selectedLevel, setSelectedLevel] = useState(user?.current_level || 'Beginner');
  const [saving, setSaving] = useState(false);

  const languages = [
    { id: "English", name: "English", script: "English", icon: "🇬🇧" },
    { id: "Hindi", name: "Hindi", script: "हिंदी", icon: "🇮🇳" },
    { id: "Tamil", name: "Tamil", script: "தமிழ்", icon: "🇮🇳" },
    { id: "Telugu", name: "Telugu", script: "తెలుగు", icon: "🇮🇳" },
    { id: "Kannada", name: "Kannada", script: "ಕನ್ನಡ", icon: "🇮🇳" },
    { id: "Malayalam", name: "Malayalam", script: "മലയാളം", icon: "🇮🇳" },
    { id: "Marathi", name: "Marathi", script: "मराठी", icon: "🇮🇳" },
    { id: "Gujarati", name: "Gujarati", script: "ગુજરાતી", icon: "🇮🇳" },
    { id: "Bengali", name: "Bengali", script: "বাংলা", icon: "🇮🇳" },
    { id: "Punjabi", name: "Punjabi", script: "ਪੰਜਾਬੀ", icon: "🇮🇳" }
  ];

  const proficiencyLevels = [
    {
      id: "Beginner",
      title: t('levelBeginner') || "Beginner",
      badge: "Foundational (0-40)",
      description: t('levelFoundationalDesc') || "Foundational literacy — Alphabet, basic everyday words, simple greetings and phrases.",
      icon: "🌱",
      color: "emerald"
    },
    {
      id: "Intermediate",
      title: t('levelIntermediate') || "Intermediate",
      badge: "Functional (41-75)",
      description: t('levelFunctionalDesc') || "Functional literacy — Sentences, paragraph comprehension, conversational dialogue, and daily life tasks.",
      icon: "🌿",
      color: "teal"
    },
    {
      id: "Advanced",
      title: t('levelAdvanced') || "Advanced",
      badge: "Critical & Academic (76-100)",
      description: t('levelCriticalDesc') || "Critical and academic literacy — Advanced vocabulary, formal writing, analytical reasoning, and complex texts.",
      icon: "🌳",
      color: "indigo"
    }
  ];

  const handleSelectLanguage = (langId) => {
    setSelectedLang(langId);
    changeLanguage(langId, true);
  };

  const handleSelectLevel = (levelId) => {
    setSelectedLevel(levelId);
  };

  const handleProceedFromLanguage = () => {
    changeLanguage(selectedLang, true);
    setStep(3);
  };

  const handleSaveLanguageAndLevel = async () => {
    setSaving(true);
    try {
      if (updateLanguage) await updateLanguage(selectedLang);
      if (updateLevel) await updateLevel(selectedLevel);
      if (markOnboarded) await markOnboarded(selectedLevel);
      
      // Lock language globally
      lockLanguage(selectedLang, 'Active Learning Journey');
      setStep(4);
    } catch (err) {
      console.error("Error saving language and level:", err);
      // Still proceed on network resilience
      lockLanguage(selectedLang, 'Active Learning Journey');
      setStep(4);
    } finally {
      setSaving(false);
    }
  };

  const handleStartAssessment = () => {
    navigate('/assessment');
  };

  const handleGoToDashboard = () => {
    navigate('/dashboard');
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-8 space-y-8 px-4">
        
        {/* Step Progress Bar */}
        <div className="flex items-center justify-between gap-2">
          {[1, 2, 3, 4].map((s) => (
            <div key={s} className="flex-1 flex flex-col gap-1.5">
              <div className={`h-2.5 rounded-full transition-all ${
                s <= step ? 'bg-emerald-600' : 'bg-gray-200 dark:bg-zinc-800'
              }`} />
              <span className="text-[11px] font-semibold text-center text-gray-500 dark:text-gray-400">
                {s === 1 
                  ? (t('onboardingWelcomeTitle') || 'Welcome')
                  : s === 2 
                  ? (t('targetLanguage') || 'Target Language')
                  : s === 3
                  ? (t('levelSelectionTitle') || 'Language Level')
                  : (t('assessment') || 'Diagnostic')}
              </span>
            </div>
          ))}
        </div>

        {/* STEP 1: WELCOME SCREEN */}
        {step === 1 && (
          <div className="p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-xl space-y-6 text-center animate-in fade-in">
            <img src="/logo.png" alt="Sahaayak Logo" className="w-16 h-16 object-contain mx-auto drop-shadow-md" />

            <h2 className="text-3xl font-extrabold text-gray-900 dark:text-white">
              {t('welcomeUser') || 'Welcome to Sahaayak'}, {user?.full_name || t('learnerProfile') || 'Learner'}!
            </h2>

            <p className="text-gray-600 dark:text-gray-300 leading-relaxed max-w-lg mx-auto text-sm">
              {t('onboardingWelcomeDesc') || 'Your intelligent AI companion for mastering Indian languages through interactive lessons, voice recognition, and real-time guidance.'}
            </p>

            <div className="grid sm:grid-cols-3 gap-4 pt-4 text-left">
              <div className="p-4 rounded-2xl bg-emerald-50/60 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900/40">
                <BookOpen className="w-5 h-5 text-emerald-600 dark:text-emerald-400 mb-2" />
                <h4 className="font-bold text-sm text-gray-900 dark:text-white">{t('adaptiveLessons') || 'Adaptive Lessons'}</h4>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">{t('adaptiveLessonsDesc') || 'Structured curriculum tailored to your proficiency level.'}</p>
              </div>

              <div className="p-4 rounded-2xl bg-teal-50/60 dark:bg-teal-950/30 border border-teal-100 dark:border-teal-900/40">
                <Mic className="w-5 h-5 text-teal-600 dark:text-teal-400 mb-2" />
                <h4 className="font-bold text-sm text-gray-900 dark:text-white">{t('voiceEval') || 'Voice Studio'}</h4>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">{t('voiceEvalDesc') || 'Real-time phonemic and acoustic pronunciation analysis.'}</p>
              </div>

              <div className="p-4 rounded-2xl bg-indigo-50/60 dark:bg-indigo-950/30 border border-indigo-100 dark:border-indigo-900/40">
                <Brain className="w-5 h-5 text-indigo-600 dark:text-indigo-400 mb-2" />
                <h4 className="font-bold text-sm text-gray-900 dark:text-white">{t('aiTutorSupport') || 'AI Literacy Tutor'}</h4>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">{t('aiTutorSupportDesc') || 'Instant explanations in your preferred native language.'}</p>
              </div>
            </div>

            <button
              onClick={() => setStep(2)}
              className="w-full py-4 rounded-2xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              {t('continueToLanguage') || 'Select Target Language'}
              <ArrowRight className="w-5 h-5" />
            </button>
          </div>
        )}

        {/* STEP 2: LANGUAGE SELECTION */}
        {step === 2 && (
          <div className="p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-xl space-y-6 animate-in fade-in">
            <div className="text-center space-y-2">
              <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400 uppercase tracking-wider">Step 2 of 4</span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-gray-900 dark:text-white">{t('whichLanguageLearn') || 'Which language do you want to learn?'}</h2>
              <p className="text-sm text-gray-600 dark:text-gray-400">{t('selectTargetLanguageDesc') || 'Choose the language you want to read, write, and speak with Sahaayak.'}</p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 pt-2">
              {languages.map((lang) => {
                const isSelected = selectedLang === lang.id;
                return (
                  <button
                    key={lang.id}
                    onClick={() => handleSelectLanguage(lang.id)}
                    className={`p-4 rounded-2xl border text-center transition-all flex flex-col items-center justify-center gap-1.5 ${
                      isSelected 
                        ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400 shadow-md ring-2 ring-emerald-500/20 scale-102' 
                        : 'border-gray-200 dark:border-zinc-800 hover:border-emerald-400 dark:hover:border-zinc-700 text-gray-700 dark:text-gray-300'
                    }`}
                  >
                    <span className="text-3xl mb-1">{lang.icon}</span>
                    <span className="font-bold text-sm">{lang.name}</span>
                    <span className="text-xs opacity-75">{lang.script}</span>
                  </button>
                );
              })}
            </div>

            <div className="flex items-center gap-3 pt-4 border-t border-slate-100 dark:border-slate-800">
              <button
                onClick={() => setStep(1)}
                className="px-6 py-3.5 rounded-xl border border-gray-200 dark:border-zinc-700 text-sm font-semibold text-gray-700 dark:text-gray-300 hover:bg-gray-50"
              >
                {t('back') || 'Back'}
              </button>
              <button
                onClick={handleProceedFromLanguage}
                className="flex-1 py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
              >
                {t('continueBtn') || 'Continue to Level Selection'}
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 3: PROFICIENCY LEVEL SELECTION */}
        {step === 3 && (
          <div className="p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-xl space-y-6 animate-in fade-in">
            <div className="text-center space-y-2">
              <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400 uppercase tracking-wider">Step 3 of 4</span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-gray-900 dark:text-white">
                {t('selectLanguageLevel') || 'Select Your Language Level'}
              </h2>
              <p className="text-sm text-gray-600 dark:text-gray-400 max-w-md mx-auto">
                {t('selectLanguageLevelDesc') || 'Choose the proficiency level that best matches your current reading and comprehension ability.'}
              </p>
            </div>

            <div className="space-y-4 pt-2">
              {proficiencyLevels.map((lvl) => {
                const isSelected = selectedLevel === lvl.id;
                return (
                  <div
                    key={lvl.id}
                    onClick={() => handleSelectLevel(lvl.id)}
                    className={`p-5 rounded-2xl border transition-all cursor-pointer flex items-start gap-4 ${
                      isSelected
                        ? 'border-emerald-600 bg-emerald-50/70 dark:bg-emerald-950/50 shadow-md ring-2 ring-emerald-500/20'
                        : 'border-slate-200 dark:border-zinc-800 hover:border-emerald-300 dark:hover:border-zinc-700'
                    }`}
                  >
                    <div className="text-3xl shrink-0 mt-0.5">{lvl.icon}</div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <h3 className="font-extrabold text-base text-slate-900 dark:text-white">{lvl.title}</h3>
                          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400">
                            {lvl.badge}
                          </span>
                        </div>
                        <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                          isSelected ? 'border-emerald-600 bg-emerald-600 text-white' : 'border-slate-300 dark:border-zinc-600'
                        }`}>
                          {isSelected && <CheckCircle2 className="w-3.5 h-3.5" />}
                        </div>
                      </div>
                      <p className="text-xs text-slate-600 dark:text-slate-300 mt-1.5 leading-relaxed">
                        {lvl.description}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="flex items-center gap-3 pt-4 border-t border-slate-100 dark:border-slate-800">
              <button
                onClick={() => setStep(2)}
                className="px-6 py-3.5 rounded-xl border border-gray-200 dark:border-zinc-700 text-sm font-semibold text-gray-700 dark:text-gray-300 hover:bg-gray-50"
              >
                {t('back') || 'Back'}
              </button>
              <button
                onClick={handleSaveLanguageAndLevel}
                disabled={saving}
                className="flex-1 py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
              >
                {saving ? (t('saving') || 'Saving Setup...') : (t('saveLevelProceed') || 'Save Language & Level')}
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 4: ASSESSMENT OR DIRECT ENTRY */}
        {step === 4 && (
          <div className="p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-xl space-y-6 text-center animate-in fade-in">
            <div className="w-16 h-16 rounded-2xl bg-emerald-100 dark:bg-emerald-950/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center mx-auto shadow-inner">
              <CheckCircle2 className="w-9 h-9" />
            </div>

            <div className="space-y-1">
              <h2 className="text-2xl sm:text-3xl font-extrabold text-gray-900 dark:text-white">
                {t('readyForAssessment') || 'Language Setup Complete!'}
              </h2>
              <p className="text-sm text-gray-600 dark:text-gray-300 max-w-md mx-auto">
                {t('assessmentIntro') || 'Take our calibrated literacy diagnostic assessment to establish your baseline or begin exploring interactive learning modules.'}
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-emerald-50/50 dark:bg-zinc-800/60 border border-emerald-200/60 dark:border-zinc-700/60 text-xs text-gray-700 dark:text-gray-300 space-y-1.5 text-left">
              <div className="flex justify-between items-center font-bold">
                <span>🌐 {t('learningLanguage') || 'Target Language'}: <span className="text-emerald-600 dark:text-emerald-400">{selectedLang}</span></span>
                <span>📊 {t('level') || 'Level'}: <span className="text-emerald-600 dark:text-emerald-400">{selectedLevel}</span></span>
              </div>
              <p className="text-[11px] text-gray-500 dark:text-gray-400">
                🔒 {t('languageLockedNotice') || 'Target language is locked for your active journey. You can adjust this anytime via your profile.'}
              </p>
            </div>

            <div className="space-y-3 pt-2">
              <button
                onClick={handleStartAssessment}
                className="w-full py-4 rounded-2xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
              >
                {t('beginAssessmentBtn') || 'Start Diagnostic Assessment'}
                <ArrowRight className="w-5 h-5" />
              </button>

              <button
                onClick={handleGoToDashboard}
                className="w-full py-3 rounded-xl border border-slate-200 dark:border-zinc-700 text-sm font-semibold text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-zinc-800 transition-all"
              >
                {t('goToDashboard') || 'Go directly to Dashboard'}
              </button>
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
