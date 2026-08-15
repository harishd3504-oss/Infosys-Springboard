import React, { useState, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import AppLayout from '../layouts/AppLayout';
import { User, Flame, Sparkles, Globe, BookOpen, Trophy, ShieldCheck, Camera, Loader2 } from 'lucide-react';

export default function ProfilePage() {
  const { user, uploadPhoto, updateLanguage } = useAuth();
  const { t, changeLanguage } = useLanguage();
  const [editing, setEditing] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [selectedLearningLang, setSelectedLearningLang] = useState(user?.learning_language || 'English');
  const fileInputRef = useRef(null);

  const allLanguages = [
    "English", "Hindi", "Tamil", "Telugu", "Kannada", "Malayalam", "Marathi", "Gujarati", "Bengali", "Punjabi"
  ];

  const handleSave = async () => {
    setSaving(true);
    try {
      if (selectedLearningLang !== user?.learning_language) {
        await updateLanguage(selectedLearningLang);
        changeLanguage(selectedLearningLang);
      }
      setEditing(false);
    } catch (err) {
      console.error("Failed to update profile", err);
    } finally {
      setSaving(false);
    }
  };

  const currentLevelLabel = user?.current_level === 'Intermediate'
    ? t('levelIntermediate')
    : user?.current_level === 'Advanced'
    ? t('levelAdvanced')
    : t('levelBeginner');

  const stats = [
    { label: t('totalXP'), value: `${user?.xp || 0} XP`, icon: Sparkles, color: 'emerald' },
    { label: t('streak'), value: `${user?.streak_days || 1} ${t('days')}`, icon: Flame, color: 'amber' },
    { label: t('level'), value: currentLevelLabel, icon: BookOpen, color: 'teal' },
    { label: t('learningLanguage'), value: user?.learning_language || 'English', icon: Globe, color: 'indigo' },
  ];

  const colorMap = {
    emerald: 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 border-emerald-200/60 dark:border-emerald-900/40',
    amber: 'bg-amber-50 dark:bg-amber-950/40 text-amber-600 dark:text-amber-400 border-amber-200/60 dark:border-amber-900/40',
    teal: 'bg-teal-50 dark:bg-teal-950/40 text-teal-600 dark:text-teal-400 border-teal-200/60 dark:border-teal-900/40',
    indigo: 'bg-indigo-50 dark:bg-indigo-950/40 text-indigo-600 dark:text-indigo-400 border-indigo-200/60 dark:border-indigo-900/40',
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-6 space-y-8">
        <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">{t('myProfile')}</h1>

        {/* Profile Header Card */}
        <div className="p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center gap-6">
          {/* Avatar */}
          <div className="relative group shrink-0">
            {user?.profile_photo ? (
              <img 
                src={user.profile_photo.startsWith('http') ? user.profile_photo : `http://localhost:8000${user.profile_photo}`} 
                alt="Profile" 
                className="w-24 h-24 rounded-3xl object-cover shadow-xl shadow-emerald-500/20"
              />
            ) : (
              <div className="w-24 h-24 rounded-3xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center text-white text-4xl font-extrabold shadow-xl shadow-emerald-500/20">
                {(user?.full_name || user?.fullName || 'U')[0].toUpperCase()}
              </div>
            )}
            
            <div 
              onClick={() => !uploading && fileInputRef.current?.click()}
              className="absolute inset-0 rounded-3xl bg-black/30 opacity-0 group-hover:opacity-100 flex items-center justify-center transition-opacity cursor-pointer"
            >
              {uploading ? <Loader2 className="w-6 h-6 text-white animate-spin" /> : <Camera className="w-6 h-6 text-white" />}
            </div>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              accept="image/*"
              onChange={async (e) => {
                const file = e.target.files?.[0];
                if (file) {
                  setUploading(true);
                  try {
                    await uploadPhoto(file);
                  } catch (err) {
                    console.error("Failed to upload photo", err);
                  } finally {
                    setUploading(false);
                  }
                }
              }}
            />
          </div>

          {/* User Info */}
          <div className="text-center sm:text-left space-y-2 flex-1">
            <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">
              {user?.full_name || user?.fullName || t('learnerProfile')}
            </h2>
            <p className="text-sm text-slate-500 dark:text-slate-400">{user?.email}</p>
            <div className="flex items-center gap-2 flex-wrap justify-center sm:justify-start">
              <span className="px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 text-xs font-bold">
                {user?.role === 'Admin' ? t('adminRole') : t('learnerProfile')}
              </span>
              <span className="px-3 py-1 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 text-xs font-semibold flex items-center gap-1">
                <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" />
                {user?.is_onboarded ? t('onboardedStatus') : t('notOnboardedStatus')}
              </span>
            </div>
          </div>
        </div>

        {/* Learning Stats */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {stats.map(({ label, value, icon: Icon, color }) => (
            <div key={label} className={`p-5 rounded-2xl border ${colorMap[color]} flex flex-col items-center text-center gap-2 shadow-sm`}>
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${colorMap[color]}`}>
                <Icon className="w-5 h-5" />
              </div>
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{label}</p>
              <p className="text-xl font-extrabold text-slate-900 dark:text-white">{value}</p>
            </div>
          ))}
        </div>

        {/* Account Details Card */}
        <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <User className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('accountDetails')}
            </h3>
            <button
              onClick={() => setEditing(e => !e)}
              className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 hover:underline"
            >
              {editing ? t('cancel') : t('edit')}
            </button>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('fullName')}</p>
              <p className="text-sm font-semibold text-slate-900 dark:text-white">{user?.full_name || user?.fullName || '-'}</p>
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('emailAddress')}</p>
              <p className="text-sm font-semibold text-slate-900 dark:text-white">{user?.email || '-'}</p>
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('learningLanguage')}</p>
              {editing ? (
                <select
                  value={selectedLearningLang}
                  onChange={(e) => setSelectedLearningLang(e.target.value)}
                  className="w-full p-2 rounded-lg text-sm bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500"
                >
                  {allLanguages.map((l) => (
                    <option key={l} value={l}>{l}</option>
                  ))}
                </select>
              ) : (
                <p className="text-sm font-semibold text-slate-900 dark:text-white">{user?.learning_language || 'English'}</p>
              )}
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('proficiency')}</p>
              <p className="text-sm font-semibold text-slate-900 dark:text-white">{currentLevelLabel}</p>
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('memberSince')}</p>
              <p className="text-sm font-semibold text-slate-900 dark:text-white">{user?.created_at ? new Date(user.created_at).toLocaleDateString() : '-'}</p>
            </div>
          </div>

          {editing && (
            <button
              onClick={handleSave}
              disabled={saving}
              className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm transition-all shadow-sm flex items-center justify-center gap-2"
            >
              {saving ? t('saving') : t('save')}
            </button>
          )}
        </div>

        {/* Achievements Preview */}
        <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Trophy className="w-5 h-5 text-amber-500" />
            {t('achievements')}
          </h3>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {t('achievementsPreviewDesc')}
          </p>
          <div className="grid grid-cols-3 sm:grid-cols-6 gap-3">
            {[
              { icon: '🌱', name: t('badgeFirstSteps') },
              { icon: '🎯', name: t('badgeQuizMaster') },
              { icon: '🎙️', name: t('badgeClearVoice') },
              { icon: '🔥', name: t('badgeOnFire') },
              { icon: '⭐', name: t('badgeStarReader') },
              { icon: '🏆', name: t('badgeChampion') },
            ].map((b) => (
              <div key={b.name} className="flex flex-col items-center text-center p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 hover:scale-105 transition-all cursor-default">
                <span className="text-2xl">{b.icon}</span>
                <p className="text-[10px] font-semibold text-slate-700 dark:text-slate-300 mt-1">{b.name}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
