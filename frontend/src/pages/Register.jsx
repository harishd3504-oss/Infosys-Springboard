import React, { useState, useMemo } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { UserPlus, BookOpen, Eye, EyeOff, Check, X } from 'lucide-react';

// Password strength checker
const getPasswordStrength = (password) => {
  let score = 0;
  const checks = {
    length: password.length >= 8,
    uppercase: /[A-Z]/.test(password),
    lowercase: /[a-z]/.test(password),
    number: /[0-9]/.test(password),
    special: /[^A-Za-z0-9]/.test(password),
  };
  score = Object.values(checks).filter(Boolean).length;
  return { score, checks };
};

const strengthLabels = ['', 'passwordWeak', 'passwordFair', 'passwordGood', 'passwordStrong', 'passwordStrong'];
const strengthColors = ['', '#EF4444', '#F97316', '#EAB308', '#22C55E', '#22C55E'];
const strengthWidths = ['0%', '20%', '40%', '70%', '100%', '100%'];

const Register = () => {
  const [formData, setFormData] = useState({
    fullName: '',
    email: '',
    password: '',
    confirmPassword: '',
    age: '',
    preferredLanguage: 'English'
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  
  const { register } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const { score, checks } = useMemo(() => getPasswordStrength(formData.password), [formData.password]);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (formData.password !== formData.confirmPassword) {
      return setError('Passwords do not match');
    }
    
    if (formData.password.length < 8) {
      return setError('Password must be at least 8 characters');
    }

    setIsLoading(true);
    try {
      await register({
        fullName: formData.fullName,
        email: formData.email,
        password: formData.password,
        age: Number(formData.age),
        preferredLanguage: formData.preferredLanguage
      });
      navigate('/login');
    } catch (err) {
      setError(err.response?.data?.error || 'Registration failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4 py-8" style={{ backgroundColor: 'var(--color-bg)' }}>
      <div className="max-w-md w-full space-y-8 card">
        <div className="text-center">
          <div className="mx-auto h-12 w-12 bg-primary rounded-xl flex items-center justify-center shadow-lg shadow-primary/30">
            <BookOpen className="h-6 w-6 text-white" />
          </div>
          <h2 className="mt-6 text-3xl font-extrabold" style={{ color: 'var(--color-text)' }}>{t('createAccount')}</h2>
          <p className="mt-2 text-sm" style={{ color: 'var(--color-text-muted)' }}>{t('joinPlatform')}</p>
        </div>
        
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          {error && <div className="p-3 bg-red-500/20 border border-red-500/50 rounded-lg text-red-400 text-sm text-center">{error}</div>}
          
          <div className="space-y-4">
            <input
              name="fullName"
              type="text"
              required
              className="input-field"
              placeholder={t('fullName')}
              value={formData.fullName}
              onChange={handleChange}
            />
            <input
              name="email"
              type="email"
              required
              className="input-field"
              placeholder={t('emailAddress')}
              value={formData.email}
              onChange={handleChange}
            />
            
            {/* Password with show/hide and strength */}
            <div>
              <div className="relative">
                <input
                  name="password"
                  type={showPassword ? 'text' : 'password'}
                  required
                  className="input-field pr-10"
                  placeholder={t('password')}
                  value={formData.password}
                  onChange={handleChange}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-300 transition-colors"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>

              {/* Password strength meter */}
              {formData.password.length > 0 && (
                <div className="mt-2 space-y-2">
                  <div className="flex items-center gap-2">
                    <div className="flex-1 h-1.5 rounded-full overflow-hidden" style={{ backgroundColor: 'var(--color-border)' }}>
                      <div
                        className="h-full rounded-full transition-all duration-500"
                        style={{
                          width: strengthWidths[score],
                          backgroundColor: strengthColors[score],
                        }}
                      />
                    </div>
                    <span className="text-xs font-medium" style={{ color: strengthColors[score] }}>
                      {t(strengthLabels[score])}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-1 text-xs">
                    {[
                      { label: '8+ characters', ok: checks.length },
                      { label: 'Uppercase letter', ok: checks.uppercase },
                      { label: 'Number', ok: checks.number },
                      { label: 'Special character', ok: checks.special },
                    ].map((c) => (
                      <div key={c.label} className="flex items-center gap-1" style={{ color: c.ok ? '#22C55E' : 'var(--color-text-muted)' }}>
                        {c.ok ? <Check className="w-3 h-3" /> : <X className="w-3 h-3" />}
                        {c.label}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Confirm password */}
            <div className="relative">
              <input
                name="confirmPassword"
                type={showConfirmPassword ? 'text' : 'password'}
                required
                className="input-field pr-10"
                placeholder={t('confirmPassword')}
                value={formData.confirmPassword}
                onChange={handleChange}
              />
              <button
                type="button"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-300 transition-colors"
              >
                {showConfirmPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <input
                name="age"
                type="number"
                min="1"
                required
                className="input-field"
                placeholder={t('age')}
                value={formData.age}
                onChange={handleChange}
              />
              <select
                name="preferredLanguage"
                required
                className="input-field"
                value={formData.preferredLanguage}
                onChange={handleChange}
              >
                <option value="English">English</option>
                <option value="Tamil">Tamil / தமிழ்</option>
                <option value="Hindi">Hindi / हिंदी</option>
                <option value="Telugu">Telugu / తెలుగు</option>
                <option value="Malayalam">Malayalam / മലയാളം</option>
                <option value="Kannada">Kannada / ಕನ್ನಡ</option>
              </select>
            </div>
          </div>

          <div>
            <button
              type="submit"
              disabled={isLoading}
              className="btn-primary w-full flex justify-center items-center gap-2"
            >
              {isLoading ? t('creatingAccount') : (
                <>
                  <UserPlus className="w-5 h-5" />
                  {t('createAccount')}
                </>
              )}
            </button>
          </div>
          
          <div className="text-center">
            <Link to="/login" className="text-sm text-primary hover:text-indigo-400 font-medium">
              {t('alreadyHaveAccount')}
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
};

export default Register;
