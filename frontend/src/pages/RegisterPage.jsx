import React, { useState, useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import PublicLayout from '../layouts/PublicLayout';
import { Sparkles, User, Mail, Lock, Globe, AlertCircle, RefreshCw, Eye, EyeOff, CheckCircle2, XCircle } from 'lucide-react';

export default function RegisterPage() {
  const { register, login } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    fullName: '',
    email: '',
    password: '',
    nativeLanguage: 'Hindi'
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  // Password strength logic
  const passwordStrength = useMemo(() => {
    const p = formData.password;
    const checks = {
      length: p.length >= 8,
      uppercase: /[A-Z]/.test(p),
      number: /[0-9]/.test(p),
      special: /[^A-Za-z0-9]/.test(p),
    };
    const passed = Object.values(checks).filter(Boolean).length;
    let level = 'None';
    let color = 'bg-gray-200 dark:bg-zinc-700';
    let width = 'w-0';
    if (passed === 1) { level = t('passwordWeak'); color = 'bg-red-500'; width = 'w-1/4'; }
    else if (passed === 2) { level = t('passwordFair'); color = 'bg-amber-500'; width = 'w-2/4'; }
    else if (passed === 3) { level = t('passwordGood'); color = 'bg-blue-500'; width = 'w-3/4'; }
    else if (passed === 4) { level = t('passwordStrong'); color = 'bg-emerald-500'; width = 'w-full'; }
    return { checks, level, color, width, passed };
  }, [formData.password, t]);

  const nativeLanguages = [
    "Hindi", "Tamil", "Telugu", "Kannada", "Malayalam", "English"
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!formData.fullName || !formData.email || !formData.password) {
      setError(t('noResults')); // Fallback error check or general text
      return;
    }
    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters long.');
      return;
    }
    if (passwordStrength.passed < 2) {
      setError('Please choose a stronger password.');
      return;
    }

    setLoading(true);
    try {
      await register({
        fullName: formData.fullName,
        email: formData.email,
        password: formData.password,
        preferredLanguage: formData.nativeLanguage,
        age: 25 // default age since not in UI
      });
      // Auto-login after registration
      await login(formData.email, formData.password);
      
      // Mandatory first login onboarding redirect
      navigate('/onboarding');
    } catch (err) {
      const msg = err.response?.data?.error || err.response?.data?.detail || 'Registration failed. Please try again.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <PublicLayout>
      <div className="w-full max-w-md">
        <div className="claude-card p-8 space-y-6">
          
          <div className="text-center space-y-2">
            <div className="w-12 h-12 rounded-2xl bg-emerald-600 text-white flex items-center justify-center mx-auto shadow-md shadow-emerald-600/20">
              <Sparkles className="w-6 h-6" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">{t('createYourAccount')}</h2>
            <p className="text-sm text-gray-600 dark:text-gray-400">{t('joinThousands')}</p>
          </div>

          {error && (
            <div className="p-3.5 rounded-xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/40 text-red-700 dark:text-red-400 text-sm flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            
            {/* Full Name */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider mb-1.5">
                {t('fullName')}
              </label>
              <div className="relative">
                <User className="w-5 h-5 absolute left-3 top-3 text-gray-400" />
                <input
                  type="text"
                  required
                  placeholder="e.g. Aarav Sharma"
                  value={formData.fullName}
                  onChange={(e) => setFormData({ ...formData, fullName: e.target.value })}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
                />
              </div>
            </div>

            {/* Email */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider mb-1.5">
                {t('emailAddress')}
              </label>
              <div className="relative">
                <Mail className="w-5 h-5 absolute left-3 top-3 text-gray-400" />
                <input
                  type="email"
                  required
                  placeholder="name@example.com"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
                />
              </div>
            </div>

            {/* Password */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider mb-1.5">
                {t('password')}
              </label>
              <div className="relative">
                <Lock className="w-5 h-5 absolute left-3 top-3 text-gray-400" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  placeholder="At least 8 characters"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  className="w-full pl-10 pr-10 py-2.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(p => !p)}
                  className="absolute right-3 top-3 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition-colors"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>

              {/* Strength Bar */}
              {formData.password.length > 0 && (
                <div className="mt-2 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-gray-500">{t('passwordStrengthLabel')}</span>
                    <span className={`text-xs font-bold ${
                      passwordStrength.level === t('passwordStrong') ? 'text-emerald-600 dark:text-emerald-400' :
                      passwordStrength.level === t('passwordGood') ? 'text-blue-600 dark:text-blue-400' :
                      passwordStrength.level === t('passwordFair') ? 'text-amber-600 dark:text-amber-400' :
                      'text-red-600 dark:text-red-400'
                    }`}>{passwordStrength.level}</span>
                  </div>
                  <div className="w-full h-1.5 bg-gray-100 dark:bg-zinc-700 rounded-full overflow-hidden">
                    <div className={`h-full rounded-full transition-all duration-500 ${passwordStrength.color} ${passwordStrength.width}`} />
                  </div>

                  {/* Criteria checklist */}
                  <div className="grid grid-cols-2 gap-1 mt-1">
                    {[
                      { ok: passwordStrength.checks.length, label: t('eightChars') },
                      { ok: passwordStrength.checks.uppercase, label: t('uppercaseLetter') },
                      { ok: passwordStrength.checks.number, label: t('numberDigit') },
                      { ok: passwordStrength.checks.special, label: t('specialChar') },
                    ].map((c, i) => (
                      <div key={i} className="flex items-center gap-1.5">
                        {c.ok
                          ? <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                          : <XCircle className="w-3.5 h-3.5 text-gray-300 dark:text-zinc-600 shrink-0" />
                        }
                        <span className={`text-[11px] ${c.ok ? 'text-emerald-700 dark:text-emerald-400' : 'text-gray-400 dark:text-gray-500'}`}>
                          {c.label}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Preferred Native Language */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider mb-1.5">
                {t('preferredLanguage')}
              </label>
              <div className="relative">
                <Globe className="w-5 h-5 absolute left-3 top-3 text-gray-400" />
                <select
                  value={formData.nativeLanguage}
                  onChange={(e) => setFormData({ ...formData, nativeLanguage: e.target.value })}
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
                >
                  {nativeLanguages.map((lang) => (
                    <option key={lang} value={lang}>{lang}</option>
                  ))}
                </select>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  {t('loading')}
                </>
              ) : (
                t('createAccountBtn')
              )}
            </button>
          </form>

          <p className="text-center text-sm text-gray-600 dark:text-gray-400 pt-2">
            {t('alreadyAccount')}{' '}
            <Link to="/login" className="font-semibold text-emerald-600 dark:text-emerald-400 hover:underline">
              {t('logIn')}
            </Link>
          </p>

        </div>
      </div>
    </PublicLayout>
  );
}
