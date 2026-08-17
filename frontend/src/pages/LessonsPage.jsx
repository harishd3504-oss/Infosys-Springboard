import React, { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { lessonService } from '../services/api';
import { useAuth } from '../context/AuthContext';
import AppLayout from '../layouts/AppLayout';
import SkeletonLoader from '../components/SkeletonLoader';
import { useLanguage } from '../context/LanguageContext';
import { Play, Award, Sparkles, BookMarked, CheckCircle2, BookOpen } from 'lucide-react';

export default function LessonsPage() {
  const { user } = useAuth();
  const { t, language } = useLanguage();
  const [searchParams] = useSearchParams();
  const initialCategory = searchParams.get('category') || 'All';

  const [lessons, setLessons] = useState([]);
  const [allLessons, setAllLessons] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState(initialCategory);
  const [loading, setLoading] = useState(true);

  const categories = ["All", "Alphabet", "Words", "Sentences", "Reading", "Conversation", "Grammar", "Vocabulary"];

  const categoryLabels = {
    All: t('catAll') || 'All',
    Alphabet: t('catAlphabet') || 'Alphabet',
    Words: t('catWords') || 'Words',
    Sentences: t('catSentences') || 'Sentences',
    Reading: t('catReading') || 'Reading',
    Conversation: t('catConversation') || 'Conversation',
    Grammar: t('catGrammar') || 'Grammar',
    Vocabulary: t('catVocabulary') || 'Vocabulary',
    General: t('catGeneral') || 'General'
  };

  const categoryIcons = {
    All: '🌟', Alphabet: '🔤', Words: '📝', Sentences: '📖', Reading: '📚',
    Conversation: '💬', Grammar: '✍️', Vocabulary: '🗂️', General: '📌'
  };

  useEffect(() => {
    const catFromUrl = searchParams.get('category');
    if (catFromUrl) {
      setSelectedCategory(catFromUrl);
    }
  }, [searchParams]);

  useEffect(() => {
    setLoading(true);
    const activeLang = language || user?.learning_language || 'English';
    lessonService.getLessons(null, activeLang)
      .then(res => {
        setAllLessons(res.data);
        setLessons(res.data);
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [language, user?.learning_language]);

  useEffect(() => {
    if (selectedCategory === 'All') {
      setLessons(allLessons);
    } else {
      const filtered = allLessons.filter(l => {
        const cat = (l.category || '').toLowerCase();
        const sel = selectedCategory.toLowerCase();
        if (cat === sel) return true;
        if (sel === 'words' && (cat === 'words' || cat === 'vocabulary')) return true;
        if (sel === 'vocabulary' && (cat === 'vocabulary' || cat === 'words' || (l.vocabulary_cards && l.vocabulary_cards.length > 0))) return true;
        return false;
      });
      setLessons(filtered);
    }
  }, [selectedCategory, allLessons]);

  // Group lessons by category for display
  const grouped = lessons.reduce((acc, les) => {
    const cat = les.category || 'General';
    if (!acc[cat]) acc[cat] = [];
    acc[cat].push(les);
    return acc;
  }, {});

  return (
    <AppLayout>
      <div className="max-w-6xl mx-auto py-6 space-y-8 px-4">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/60 text-emerald-700 dark:text-emerald-400 text-xs font-semibold mb-2">
            <Sparkles className="w-3.5 h-3.5" />
            <span>{allLessons.length} {t('lessonsAvailable')}</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {t('lessonsCatalogTitle')}
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            {t('lessonsCatalogSubtitle')}
          </p>
        </div>

        {/* Category Pills */}
        <div className="flex overflow-x-auto gap-2 pb-2 justify-center flex-wrap">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold whitespace-nowrap transition-all ${
                selectedCategory === cat
                  ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20'
                  : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700'
              }`}
            >
              {categoryIcons[cat] || '📌'} {categoryLabels[cat] || cat}
            </button>
          ))}
        </div>

        {/* Lessons Grid */}
        {loading ? (
          <SkeletonLoader count={4} height="h-32" />
        ) : lessons.length === 0 ? (
          <div className="text-center py-20 space-y-4">
            <BookMarked className="w-16 h-16 text-slate-300 dark:text-slate-600 mx-auto" />
            <p className="text-slate-600 dark:text-slate-400 text-lg font-semibold">{t('noLessonsCategory')}</p>
            <p className="text-sm text-slate-400">{t('trySelectingDifferent')}</p>
            <button
              onClick={() => setSelectedCategory('All')}
              className="mt-2 px-6 py-2 bg-emerald-600 text-white rounded-xl font-semibold text-sm"
            >
              {t('viewAllLessons')}
            </button>
          </div>
        ) : (
          <div className="space-y-10">
            {Object.entries(grouped).map(([category, catLessons]) => (
              <div key={category}>
                {/* Category Section Header */}
                <div className="flex items-center gap-3 mb-4">
                  <span className="text-2xl">{categoryIcons[category] || '📌'}</span>
                  <div>
                    <h2 className="text-xl font-bold text-slate-900 dark:text-white">{categoryLabels[category] || category}</h2>
                    <p className="text-xs text-slate-500">{catLessons.length} {t('lessonsCountLabel')}</p>
                  </div>
                  <div className="flex-1 h-px bg-slate-200 dark:bg-slate-800 ml-2" />
                </div>
                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
                  {catLessons.map((les) => (
                    <div key={les.id} className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col justify-between space-y-4 hover:shadow-lg transition-all">
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-[11px] font-bold px-2.5 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 uppercase tracking-wider">
                            {categoryLabels[les.category] || les.category}
                          </span>
                          <div className="flex items-center gap-2">
                            {les.is_completed && (
                              <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-green-100 dark:bg-green-950 text-green-700 dark:text-green-400 flex items-center gap-1">
                                <CheckCircle2 className="w-3 h-3" />
                                {t('completed') || 'Completed'}
                              </span>
                            )}
                            <span className="text-xs text-amber-600 dark:text-amber-400 font-semibold flex items-center gap-1">
                              <Award className="w-3.5 h-3.5" /> +{les.xp_reward} XP
                            </span>
                          </div>
                        </div>

                        <h3 className="text-lg font-bold text-slate-900 dark:text-white leading-snug">
                          {les.title}
                        </h3>

                        <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-3 leading-relaxed">
                          {les.description}
                        </p>
                      </div>

                      <Link
                        to={`/lessons/${les.id}`}
                        className={`w-full py-2.5 rounded-xl text-white font-semibold text-xs shadow-md transition-all flex items-center justify-center gap-2 active:scale-95 ${
                          les.is_completed
                            ? 'bg-slate-700 hover:bg-slate-800'
                            : 'bg-emerald-600 hover:bg-emerald-700 shadow-emerald-600/20'
                        }`}
                      >
                        {les.is_completed ? (
                          <>
                            <BookOpen className="w-3.5 h-3.5" />
                            {t('reviewLessonBtn') || 'Review Lesson'}
                          </>
                        ) : (
                          <>
                            <Play className="w-3.5 h-3.5 fill-white" />
                            {t('startInteractiveLesson')}
                          </>
                        )}
                      </Link>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

      </div>
    </AppLayout>
  );
}
