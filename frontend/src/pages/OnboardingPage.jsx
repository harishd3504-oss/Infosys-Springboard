import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import AppLayout from '../layouts/AppLayout';
import { Sparkles, Globe, ArrowRight, CheckCircle2, BookOpen, Mic, Brain } from 'lucide-react';

export default function OnboardingPage() {
  const { user, updateLanguage } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [selectedLang, setSelectedLang] = useState(user?.learning_language || 'English');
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

  const handleNextStep2 = async () => {
    setSaving(true);
    try {
      await updateLanguage(selectedLang);
      setStep(3);
    } catch (err) {
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const handleStartAssessment = () => {
    navigate('/assessment');
  };

  return (
    <AppLayout>
      <div className="max-w-2xl mx-auto py-8 space-y-8">
        
        {/* Step Progress Bar */}
        <div className="flex items-center justify-between gap-2">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex-1 flex flex-col gap-1.5">
              <div className={`h-2 rounded-full transition-all ${
                s <= step ? 'bg-emerald-600' : 'bg-gray-200 dark:bg-zinc-800'
              }`} />
              <span className="text-[11px] font-semibold text-center text-gray-500 dark:text-gray-400">
                {s === 1 ? 'Welcome' : s === 2 ? 'Target Language' : 'Initial Check'}
              </span>
            </div>
          ))}
        </div>

        {/* STEP 1: WELCOME SCREEN */}
        {step === 1 && (
          <div className="claude-card p-8 space-y-6 text-center animate-in fade-in">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-500 text-white flex items-center justify-center mx-auto shadow-lg shadow-emerald-500/20">
              <Sparkles className="w-8 h-8" />
            </div>

            <h2 className="text-3xl font-extrabold text-gray-900 dark:text-white">
              Welcome to Sahaayak, {user?.full_name || 'Learner'}!
            </h2>

            <p className="text-gray-600 dark:text-gray-300 leading-relaxed max-w-lg mx-auto">
              We are excited to guide your personalized literacy journey. Sahaayak helps you build reading, writing, and speaking confidence through AI technology.
            </p>

            <div className="grid sm:grid-cols-3 gap-4 pt-4 text-left">
              <div className="p-4 rounded-xl bg-emerald-50/60 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900/40">
                <BookOpen className="w-5 h-5 text-emerald-600 dark:text-emerald-400 mb-2" />
                <h4 className="font-semibold text-sm text-gray-900 dark:text-white">Adaptive Lessons</h4>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">Lessons tailored to your exact proficiency level.</p>
              </div>

              <div className="p-4 rounded-xl bg-emerald-50/60 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900/40">
                <Mic className="w-5 h-5 text-emerald-600 dark:text-emerald-400 mb-2" />
                <h4 className="font-semibold text-sm text-gray-900 dark:text-white">Voice Evaluation</h4>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">Practice speaking with real-time Sarvam AI feedback.</p>
              </div>

              <div className="p-4 rounded-xl bg-emerald-50/60 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900/40">
                <Brain className="w-5 h-5 text-emerald-600 dark:text-emerald-400 mb-2" />
                <h4 className="font-semibold text-sm text-gray-900 dark:text-white">AI Tutor Support</h4>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">Get immediate answers in your preferred native language.</p>
              </div>
            </div>

            <button
              onClick={() => setStep(2)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              Continue to Select Language
              <ArrowRight className="w-5 h-5" />
            </button>
          </div>
        )}

        {/* STEP 2: LANGUAGE SELECTION */}
        {step === 2 && (
          <div className="claude-card p-8 space-y-6 animate-in fade-in">
            <div className="text-center space-y-2">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">What language would you like to learn?</h2>
              <p className="text-sm text-gray-600 dark:text-gray-400">Select your target learning language below.</p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
              {languages.map((lang) => {
                const isSelected = selectedLang === lang.id;
                return (
                  <button
                    key={lang.id}
                    onClick={() => setSelectedLang(lang.id)}
                    className={`p-4 rounded-2xl border text-center transition-all flex flex-col items-center justify-center gap-1 ${
                      isSelected 
                        ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400 shadow-md ring-2 ring-emerald-500/20' 
                        : 'border-gray-200 dark:border-zinc-800 hover:border-gray-300 dark:hover:border-zinc-700 text-gray-700 dark:text-gray-300'
                    }`}
                  >
                    <span className="text-3xl mb-1">{lang.icon}</span>
                    <span className="font-bold text-sm">{lang.name}</span>
                    <span className="text-[11px] opacity-75">{lang.script}</span>
                  </button>
                );
              })}
            </div>

            <div className="flex items-center gap-3 pt-4">
              <button
                onClick={() => setStep(1)}
                className="px-6 py-3 rounded-xl border border-gray-200 dark:border-zinc-700 text-sm font-semibold text-gray-700 dark:text-gray-300 hover:bg-gray-50"
              >
                Back
              </button>
              <button
                onClick={handleNextStep2}
                disabled={saving}
                className="flex-1 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
              >
                Save Language & Proceed
                <ArrowRight className="w-5 h-5" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 3: INITIAL ASSESSMENT PROMPT */}
        {step === 3 && (
          <div className="claude-card p-8 space-y-6 text-center animate-in fade-in">
            <div className="w-16 h-16 rounded-2xl bg-amber-100 dark:bg-amber-950/60 text-amber-600 dark:text-amber-400 flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-8 h-8" />
            </div>

            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Ready for your Placement Assessment</h2>
            <p className="text-gray-600 dark:text-gray-300 leading-relaxed max-w-md mx-auto">
              We will evaluate your reading, writing, vocabulary, listening, and speaking skills to automatically generate your personal learning path.
            </p>

            <div className="p-4 rounded-xl bg-gray-50 dark:bg-zinc-800/60 border border-gray-200/60 dark:border-zinc-700/60 text-xs text-gray-600 dark:text-gray-400 space-y-1">
              <p>🎯 Placement Categories:</p>
              <p><strong>Beginner (0-40)</strong> | <strong>Intermediate (41-75)</strong> | <strong>Advanced (76-100)</strong></p>
            </div>

            <button
              onClick={handleStartAssessment}
              className="w-full py-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              Begin Initial Assessment
              <ArrowRight className="w-5 h-5" />
            </button>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
