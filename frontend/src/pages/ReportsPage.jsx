import React, { useState, useEffect } from 'react';
import AppLayout from '../layouts/AppLayout';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import SkeletonLoader from '../components/SkeletonLoader';
import { BarChart2, Printer, Award, BookOpen, Clock, Target, Calendar } from 'lucide-react';

export default function ReportsPage() {
  const { user } = useAuth();
  const { t, language } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/reports')
      .then(res => setData(res.data))
      .catch(err => {
        console.error(err);
        return api.get('/progress').then(res => setData(res.data));
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return (
      <AppLayout>
        <div className="max-w-5xl mx-auto py-8">
          <SkeletonLoader count={1} height="h-[500px]" />
        </div>
      </AppLayout>
    );
  }

  const currentDate = new Date().toLocaleDateString('en-US', {
    year: 'numeric', month: 'long', day: 'numeric'
  });

  const skills = [
    { skill: t('readingComp'), score: 85 },
    { skill: t('writingStructure'), score: 75 },
    { skill: t('vocabContext'), score: 90 },
    { skill: t('listeningPronunciation'), score: 80 }
  ];

  const assignedLevelLabel = (data?.current_level || user?.current_level) === 'Intermediate'
    ? t('levelIntermediate')
    : (data?.current_level || user?.current_level) === 'Advanced'
    ? t('levelAdvanced')
    : t('levelBeginner');

  return (
    <AppLayout>
      <style>
        {`
          @media print {
            body { background-color: white !important; color: black !important; }
            .no-print { display: none !important; }
            .print-only { display: block !important; }
            .report-card { border: 1px solid #e5e7eb !important; box-shadow: none !important; background: white !important; color: black !important; }
            h1, h2, h3, h4, p, span { color: black !important; }
            .bg-emerald-600 { background-color: #059669 !important; color: white !important; -webkit-print-color-adjust: exact; }
          }
        `}
      </style>

      <div className="max-w-5xl mx-auto py-6 space-y-6 px-4">
        
        {/* Actions Bar (No Print) */}
        <div className="flex flex-wrap items-center justify-between gap-4 no-print bg-white dark:bg-[#151F32] p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div>
            <h1 className="text-xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <BarChart2 className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('performanceReportsTitle')}
            </h1>
            <p className="text-sm text-slate-500 dark:text-slate-400">{t('performanceReportsSubtitle')}</p>
          </div>
          <button
            onClick={handlePrint}
            className="flex items-center gap-2 px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-xl transition-all shadow-sm active:scale-95"
          >
            <Printer className="w-4 h-4" />
            {t('downloadPdfReport')}
          </button>
        </div>

        {/* Printable Report Document */}
        <div className="bg-white text-slate-900 p-8 sm:p-12 rounded-2xl shadow-xl border border-slate-200 report-card" id="report-content">
          
          {/* Document Header */}
          <div className="border-b-2 border-emerald-600 pb-6 mb-8 flex items-end justify-between">
            <div>
              <h1 className="text-4xl font-black text-slate-900 tracking-tight">{t('officialLearningReport')}</h1>
              <p className="text-emerald-700 font-bold mt-1">{t('appName')} {t('platformTagline')}</p>
            </div>
            <div className="text-right">
              <p className="text-sm text-slate-500 flex items-center justify-end gap-1"><Calendar className="w-4 h-4"/> {t('dateGenerated')}</p>
              <p className="font-semibold text-slate-900">{currentDate}</p>
            </div>
          </div>

          {/* Learner Profile */}
          <div className="grid sm:grid-cols-2 gap-6 mb-8">
            <div className="bg-slate-50 p-5 rounded-xl border border-slate-200">
              <p className="text-xs text-slate-500 uppercase tracking-wider font-bold mb-1">{t('learnerName')}</p>
              <p className="text-xl font-bold text-slate-900">{user?.full_name || user?.fullName || t('learnerProfile')}</p>
              <p className="text-sm text-slate-600">{user?.email}</p>
            </div>
            <div className="bg-emerald-50 p-5 rounded-xl border border-emerald-100 flex items-center justify-between">
              <div>
                <p className="text-xs text-emerald-800 uppercase tracking-wider font-bold mb-1">{t('assignedLevel')}</p>
                <p className="text-2xl font-black text-emerald-700">{assignedLevelLabel}</p>
              </div>
              <Award className="w-12 h-12 text-emerald-500 opacity-20" />
            </div>
          </div>

          {/* Performance Metrics */}
          <h2 className="text-2xl font-bold text-slate-900 mb-4 border-b border-slate-100 pb-2">{t('overallOverview')}</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-10">
            <div className="p-4 rounded-xl border border-slate-200 text-center">
              <BookOpen className="w-6 h-6 text-emerald-600 mx-auto mb-2" />
              <p className="text-3xl font-black text-slate-900">{data?.lessons_completed || 0}</p>
              <p className="text-xs text-slate-500 uppercase font-bold mt-1">{t('lessonsDone')}</p>
            </div>
            <div className="p-4 rounded-xl border border-slate-200 text-center">
              <Target className="w-6 h-6 text-blue-600 mx-auto mb-2" />
              <p className="text-3xl font-black text-slate-900">{data?.quizzes_taken || 0}</p>
              <p className="text-xs text-slate-500 uppercase font-bold mt-1">{t('quizzesTaken')}</p>
            </div>
            <div className="p-4 rounded-xl border border-slate-200 text-center">
              <Award className="w-6 h-6 text-amber-500 mx-auto mb-2" />
              <p className="text-3xl font-black text-slate-900">{data?.xp || user?.xp || 0}</p>
              <p className="text-xs text-slate-500 uppercase font-bold mt-1">{t('totalXP')}</p>
            </div>
            <div className="p-4 rounded-xl border border-slate-200 text-center">
              <Clock className="w-6 h-6 text-purple-600 mx-auto mb-2" />
              <p className="text-3xl font-black text-slate-900">{data?.streak_days || user?.streak_days || 1} <span className="text-sm font-normal text-slate-500">{t('days')}</span></p>
              <p className="text-xs text-slate-500 uppercase font-bold mt-1">{t('activeStreak')}</p>
            </div>
          </div>

          {/* Sectional Assessment Analytics */}
          <h2 className="text-2xl font-bold text-slate-900 mb-4 border-b border-slate-100 pb-2">{t('sectionalAccuracy')}</h2>
          <div className="space-y-4 mb-10">
            {skills.map((skillItem, idx) => {
              const label = skillItem.skill || skillItem.label;
              const score = skillItem.score || 80;
              return (
                <div key={idx} className="flex items-center justify-between">
                  <span className="font-semibold text-slate-700 w-1/3">{label}</span>
                  <div className="flex-1 mx-4">
                    <div className="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
                      <div className="h-full bg-emerald-600 rounded-full transition-all duration-500" style={{ width: `${Math.min(100, Math.max(0, score))}%` }} />
                    </div>
                  </div>
                  <span className="font-bold text-slate-900 w-12 text-right">{Math.round(score)}%</span>
                </div>
              );
            })}
          </div>

          {/* Remarks */}
          <div className="bg-slate-50 p-6 rounded-xl border border-slate-200">
            <h3 className="font-bold text-slate-900 mb-2">{t('tutorRemarks')}</h3>
            <p className="text-slate-600 text-sm leading-relaxed">
              {t('tutorRemarksContent')}
            </p>
          </div>

          <div className="mt-12 text-center text-xs text-slate-400">
            <p>{t('reportFooter1')}</p>
            <p>{t('reportFooter2')}</p>
          </div>

        </div>
      </div>
    </AppLayout>
  );
}
