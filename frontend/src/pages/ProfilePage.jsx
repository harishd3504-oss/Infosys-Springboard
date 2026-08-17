import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { progressService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import { 
  User, Mail, Globe, Award, Flame, BookOpen, Sparkles, CheckCircle2, 
  AlertCircle, Camera, Loader2, Trophy, ShieldCheck, Lock, AlertTriangle, ArrowRight 
} from 'lucide-react';

const ALLOWED_IMAGE_TYPES = [
  'image/jpeg', 'image/png', 'image/webp', 'image/gif', 'image/svg+xml'
];
const MAX_AVATAR_SIZE = 5 * 1024 * 1024; // 5 MB

export default function ProfilePage() {
  const { user, uploadPhoto } = useAuth();
  const { t, language, isLanguageLocked, lockedLanguage, unlockLanguage } = useLanguage();
  const navigate = useNavigate();

  const [showResetModal, setShowResetModal] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState('');
  const [uploadError, setUploadError] = useState('');
  const [progressData, setProgressData] = useState(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    progressService.getProgress()
      .then(res => setProgressData(res.data))
      .catch(err => console.warn("Could not fetch user achievements", err));
  }, []);

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadError('');
    setUploadSuccess('');

    // 1. Validate MIME type & extension
    const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
    const isValidExt = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg'].includes(ext);
    const isValidMime = ALLOWED_IMAGE_TYPES.includes(file.type);

    if (!isValidExt && !isValidMime) {
      setUploadError(t('invalidFileType') || 'Invalid format. Please upload a JPG, PNG, WEBP, GIF, or SVG image.');
      return;
    }

    // 2. Validate file size
    if (file.size > MAX_AVATAR_SIZE) {
      setUploadError(t('fileSizeExceeded') || 'Image size exceeds maximum limit of 5MB.');
      return;
    }

    setUploading(true);
    try {
      await uploadPhoto(file);
      setUploadSuccess(t('photoUploadedSuccess') || 'Profile picture updated successfully!');
      setTimeout(() => setUploadSuccess(''), 4000);
    } catch (err) {
      console.error("Failed to upload photo", err);
      setUploadError(t('photoUploadError') || 'Failed to upload photo. Please try another image.');
    } finally {
      setUploading(false);
    }
  };

  const handleConfirmResetLanguage = () => {
    unlockLanguage();
    setShowResetModal(false);
    navigate('/onboarding');
  };

  const currentLevelLabel = (user?.current_level || progressData?.current_level) === 'Intermediate'
    ? (t('levelIntermediate') || 'Intermediate')
    : (user?.current_level || progressData?.current_level) === 'Advanced'
    ? (t('levelAdvanced') || 'Advanced')
    : (t('levelBeginner') || 'Beginner');

  const activeLang = user?.learning_language || language || 'English';

  const userPhoto = user?.profile_photo || user?.profile_picture;
  const avatarSrc = userPhoto 
    ? (userPhoto.startsWith('http') || userPhoto.startsWith('data:') ? userPhoto : `http://localhost:8000${userPhoto}`)
    : null;

  const stats = [
    { label: t('totalXP') || 'Total XP', value: `${user?.xp ?? progressData?.xp ?? 0} XP`, icon: Sparkles, color: 'emerald' },
    { label: t('streak') || 'Streak', value: `${user?.streak_days ?? progressData?.streak_days ?? 0} ${t('streakDays') || 'Days'}`, icon: Flame, color: 'amber' },
    { label: t('level') || 'Level', value: currentLevelLabel, icon: BookOpen, color: 'teal' },
    { label: t('learningLanguage') || 'Target Language', value: activeLang, icon: Globe, color: 'indigo' },
  ];

  const colorMap = {
    emerald: 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 border-emerald-200/60 dark:border-emerald-900/40',
    amber: 'bg-amber-50 dark:bg-amber-950/40 text-amber-600 dark:text-amber-400 border-amber-200/60 dark:border-amber-900/40',
    teal: 'bg-teal-50 dark:bg-teal-950/40 text-teal-600 dark:text-teal-400 border-teal-200/60 dark:border-teal-900/40',
    indigo: 'bg-indigo-50 dark:bg-indigo-950/40 text-indigo-600 dark:text-indigo-400 border-indigo-200/60 dark:border-indigo-900/40',
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-6 space-y-8 px-4">
        <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">{t('myProfile') || 'My Profile'}</h1>

        {/* Upload Feedback Messages */}
        {uploadSuccess && (
          <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300 flex items-center gap-3 text-sm font-semibold animate-in fade-in">
            <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
            {uploadSuccess}
          </div>
        )}
        {uploadError && (
          <div className="p-4 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-red-800 dark:text-red-300 flex items-center gap-3 text-sm font-semibold animate-in fade-in">
            <AlertCircle className="w-5 h-5 text-red-600 shrink-0" />
            {uploadError}
          </div>
        )}

        {/* Profile Header Card */}
        <div className="p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row items-center gap-6">
          {/* Avatar Upload */}
          <div className="relative group shrink-0">
            {avatarSrc ? (
              <img 
                src={avatarSrc} 
                alt="Profile Avatar" 
                className="w-24 h-24 rounded-3xl object-cover shadow-xl shadow-emerald-500/20 border-2 border-emerald-500/30"
              />
            ) : (
              <div className="w-24 h-24 rounded-3xl bg-gradient-to-tr from-emerald-600 to-teal-500 flex items-center justify-center text-white text-4xl font-extrabold shadow-xl shadow-emerald-500/20">
                {(user?.full_name || user?.fullName || 'U')[0].toUpperCase()}
              </div>
            )}
            
            <div 
              onClick={() => !uploading && fileInputRef.current?.click()}
              title={t('uploadNewPhoto') || 'Upload new photo (JPG, PNG, WEBP, GIF)'}
              className="absolute inset-0 rounded-3xl bg-black/40 opacity-0 group-hover:opacity-100 flex flex-col items-center justify-center transition-opacity cursor-pointer text-white"
            >
              {uploading ? (
                <Loader2 className="w-7 h-7 animate-spin" />
              ) : (
                <>
                  <Camera className="w-6 h-6 mb-1" />
                  <span className="text-[10px] font-bold uppercase tracking-wider">{t('uploadNewPhoto') || 'Upload'}</span>
                </>
              )}
            </div>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              accept=".jpg,.jpeg,.png,.webp,.gif,.svg,image/*"
              onChange={handleFileChange}
            />
          </div>

          {/* User Info */}
          <div className="text-center sm:text-left space-y-2 flex-1">
            <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">
              {user?.full_name || user?.fullName || t('learnerProfile') || 'Learner'}
            </h2>
            <p className="text-sm text-slate-500 dark:text-slate-400">{user?.email}</p>
            <div className="flex items-center gap-2 flex-wrap justify-center sm:justify-start">
              <span className="px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 text-xs font-bold">
                {user?.role === 'Admin' ? (t('adminRole') || 'Administrator') : (t('learnerProfile') || 'Learner')}
              </span>
              <span className="px-3 py-1 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 text-xs font-semibold flex items-center gap-1">
                <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" />
                {user?.is_onboarded ? (t('onboardedStatus') || 'Onboarded & Placed') : (t('notOnboardedStatus') || 'Active Learner')}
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
        <div className="p-6 sm:p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <User className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('accountDetails') || 'Account Details'}
            </h3>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
              <ShieldCheck className="w-3.5 h-3.5" />
              {t('verifiedLearner') || 'Verified Profile'}
            </span>
          </div>

          <div className="grid sm:grid-cols-2 gap-5">
            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('fullName') || 'Full Name'}</p>
              <p className="text-sm font-bold text-slate-900 dark:text-white">{user?.full_name || user?.fullName || '-'}</p>
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('emailAddress') || 'Email Address'}</p>
              <p className="text-sm font-bold text-slate-900 dark:text-white">{user?.email || '-'}</p>
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                {t('learningLanguage') || 'Target Language'}
                <span className="text-[10px] text-amber-500 font-bold bg-amber-500/10 px-1.5 py-0.5 rounded flex items-center gap-1">
                  <Lock className="w-3 h-3" /> {t('languageLockedBadge') || 'Locked'}
                </span>
              </p>
              <p className="text-sm font-bold text-slate-900 dark:text-white">{activeLang}</p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                {t('languageLockedNotice') || 'Language is locked for your learning journey.'}
              </p>
            </div>

            <div className="space-y-1">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                {t('proficiency') || 'Assigned Level'}
                <span className="text-[10px] text-teal-600 dark:text-teal-400 font-bold bg-teal-500/10 px-1.5 py-0.5 rounded">
                  {currentLevelLabel}
                </span>
              </p>
              <p className="text-sm font-bold text-slate-900 dark:text-white">{currentLevelLabel}</p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                {user?.current_level === 'Advanced' ? 'Critical and Academic' : user?.current_level === 'Intermediate' ? 'Functional Literacy' : 'Foundational Literacy'}
              </p>
            </div>

            <div className="space-y-1 sm:col-span-2">
              <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('memberSince') || 'Member Since'}</p>
              <p className="text-sm font-semibold text-slate-900 dark:text-white">{user?.created_at ? new Date(user.created_at).toLocaleDateString() : '-'}</p>
            </div>
          </div>

          {/* Controlled Language Reset Flow */}
          <div className="pt-4 border-t border-slate-200 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-0.5">
              <p className="text-xs font-bold text-slate-900 dark:text-white">
                {t('changeLanguageBtn') || 'Change Target Language'}
              </p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                {t('reconfigureJourneyDesc') || 'Switch your learning language and reconfigure your proficiency level and assessment.'}
              </p>
            </div>
            <button
              onClick={() => setShowResetModal(true)}
              className="px-4 py-2.5 rounded-xl bg-amber-500/10 hover:bg-amber-500/20 text-amber-700 dark:text-amber-300 border border-amber-500/30 text-xs font-bold transition-all flex items-center justify-center gap-1.5 shrink-0"
            >
              <Globe className="w-3.5 h-3.5" />
              {t('changeLanguageBtn') || 'Change Learning Language'}
            </button>
          </div>
        </div>

        {/* Dynamic Achievements from User Activity */}
        <div className="p-6 sm:p-8 rounded-3xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Trophy className="w-5 h-5 text-amber-500" />
              {t('platformAchievements') || 'Earned Achievements & Badges'}
            </h3>
            <span className="text-xs text-amber-600 dark:text-amber-400 font-bold px-2 py-0.5 rounded-full bg-amber-100 dark:bg-amber-950/60">
              {progressData?.achievements?.filter(a => a.is_unlocked).length || 0} / {progressData?.achievements?.length || 0} {t('unlocked') || 'Unlocked'}
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 pt-2">
            {(progressData?.achievements || []).map((b) => (
              <div 
                key={b.code || b.name} 
                className={`flex flex-col items-center text-center p-3.5 rounded-2xl border transition-all ${
                  b.is_unlocked 
                    ? 'bg-amber-50/70 dark:bg-amber-950/30 border-amber-200 dark:border-amber-900/60 shadow-sm' 
                    : 'bg-slate-50 dark:bg-slate-900/40 border-slate-200 dark:border-slate-800 opacity-50 grayscale'
                }`}
              >
                <span className="text-3xl mb-1">{b.icon}</span>
                <p className="text-xs font-bold text-slate-800 dark:text-slate-200 line-clamp-1">
                  {t(`badge_${b.code}_name`) || t(b.name) || b.name}
                </p>
                <span className="text-[10px] font-bold text-amber-600 dark:text-amber-400 mt-1">
                  {b.is_unlocked ? `+${b.xp_reward} XP` : (t('locked') || 'Locked')}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Change Language Confirmation Modal */}
        {showResetModal && (
          <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in">
            <div className="bg-white dark:bg-[#151F32] rounded-3xl border border-slate-200 dark:border-slate-800 max-w-md w-full p-6 space-y-5 shadow-2xl animate-in zoom-in-95">
              <div className="w-12 h-12 rounded-2xl bg-amber-100 dark:bg-amber-950/60 text-amber-600 dark:text-amber-400 flex items-center justify-center">
                <AlertTriangle className="w-6 h-6" />
              </div>

              <div className="space-y-2">
                <h3 className="text-xl font-extrabold text-slate-900 dark:text-white">
                  {t('changeLanguageWarningTitle') || 'Change Learning Language & Reset Journey?'}
                </h3>
                <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                  {t('changeLanguageWarning') || 'Changing your target language will restart/reconfigure your learning journey and may affect your assessment and personalized recommendations.'}
                </p>
              </div>

              <div className="p-3.5 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900/50 text-amber-800 dark:text-amber-200 text-xs">
                <p className="font-semibold">⚠️ Current Target: <span className="underline font-bold">{activeLang} ({currentLevelLabel})</span></p>
                <p className="text-[11px] mt-1 text-amber-700 dark:text-amber-300">You will be redirected to language setup to select your new target language and proficiency level.</p>
              </div>

              <div className="flex items-center gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowResetModal(false)}
                  className="flex-1 py-3 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-bold text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-all"
                >
                  {t('cancelChangeLanguage') || 'Keep Current Language'}
                </button>
                <button
                  type="button"
                  onClick={handleConfirmResetLanguage}
                  className="flex-1 py-3 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold shadow-md shadow-amber-600/20 transition-all flex items-center justify-center gap-1.5"
                >
                  {t('confirmChangeLanguage') || 'Confirm & Reset'}
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
