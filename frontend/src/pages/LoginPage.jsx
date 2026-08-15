import React, { useState, useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import PublicLayout from '../layouts/PublicLayout';
import { Sparkles, Mail, Lock, AlertCircle, RefreshCw, Eye, EyeOff } from 'lucide-react';

export default function LoginPage() {
  const { login } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [formData, setFormData] = useState({ email: '', password: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // Real-time password strength logic
  const passwordStrength = useMemo(() => {
    const p = formData.password || '';
    if (!p) return { passed: 0, level: '', color: '', width: 'w-0' };
    const checks = {
      length: p.length >= 8,
      uppercase: /[A-Z]/.test(p),
      number: /[0-9]/.test(p),
      special: /[^A-Za-z0-9]/.test(p),
    };
    const passed = Object.values(checks).filter(Boolean).length;
    let level = t('passwordWeak') || 'Weak';
    let color = 'bg-red-500';
    let width = 'w-1/4';
    if (passed === 2) { level = t('passwordFair') || 'Fair'; color = 'bg-amber-500'; width = 'w-2/4'; }
    else if (passed === 3) { level = t('passwordGood') || 'Good'; color = 'bg-blue-500'; width = 'w-3/4'; }
    else if (passed === 4) { level = t('passwordStrong') || 'Strong'; color = 'bg-emerald-500'; width = 'w-full'; }
    return { checks, level, color, width, passed };
  }, [formData.password, t]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!formData.email || !formData.password) {
      setError(t('fillAllFields') || 'Please fill in all required fields');
      return;
    }

    setLoading(true);
    try {
      const data = await login(formData.email, formData.password);
      const loggedUser = data?.user || data;
      if (!loggedUser?.is_onboarded) {
        navigate('/onboarding');
      } else {
        navigate('/dashboard');
      }
    } catch (err) {
      const msg = err.response?.data?.error || err.response?.data?.detail || 'Login failed. Please check your credentials.';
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
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">{t('signInToAccount')}</h2>
            <p className="text-sm text-gray-600 dark:text-gray-400">{t('continueJourney')}</p>
          </div>

          {error && (
            <div className="p-3.5 rounded-xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/40 text-red-700 dark:text-red-400 text-sm flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            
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
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider">
                  {t('password')}
                </label>
                {formData.password && (
                  <span className={`text-[11px] font-bold ${
                    passwordStrength.passed <= 1 ? 'text-red-500' :
                    passwordStrength.passed === 2 ? 'text-amber-500' :
                    passwordStrength.passed === 3 ? 'text-blue-500' : 'text-emerald-500'
                  }`}>
                    {t('passwordStrengthLabel') || 'Strength'}: {passwordStrength.level}
                  </span>
                )}
              </div>
              <div className="relative">
                <Lock className="w-5 h-5 absolute left-3 top-3 text-gray-400" />
                <input
                  type={showPassword ? "text" : "password"}
                  required
                  placeholder={t('passwordPlaceholder') || 'Enter your password'}
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  className="w-full pl-10 pr-10 py-2.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-3 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition-colors focus:outline-none"
                  title={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>

              {/* Password Strength Indicator Bar */}
              {formData.password && (
                <div className="mt-2 space-y-1.5 animate-in fade-in">
                  <div className="w-full h-1.5 bg-gray-200 dark:bg-zinc-700 rounded-full overflow-hidden">
                    <div className={`h-full ${passwordStrength.color} ${passwordStrength.width} transition-all duration-300 rounded-full`} />
                  </div>
                </div>
              )}
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2 active:scale-95"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  {t('signingIn')}
                </>
              ) : (
                t('signIn')
              )}
            </button>
          </form>

          {/* Quick Demo Credentials note */}
          <div className="p-3 rounded-xl bg-gray-50 dark:bg-zinc-800/60 border border-gray-200/60 dark:border-zinc-700/60 text-xs text-gray-600 dark:text-gray-400 space-y-1">
            <p className="font-semibold text-gray-900 dark:text-white">{t('demoCredentialsTitle')}</p>
            <p>{t('adminRole')}: <code className="bg-gray-200 dark:bg-zinc-700 px-1 rounded">admin@sahaayak.org</code> / <code className="bg-gray-200 dark:bg-zinc-700 px-1 rounded">admin123</code></p>
          </div>

          <p className="text-center text-sm text-gray-600 dark:text-gray-400 pt-2">
            {t('noAccountYet')}{' '}
            <Link to="/register" className="font-semibold text-emerald-600 dark:text-emerald-400 hover:underline">
              {t('signUp')}
            </Link>
          </p>

        </div>
      </div>
    </PublicLayout>
  );
}
