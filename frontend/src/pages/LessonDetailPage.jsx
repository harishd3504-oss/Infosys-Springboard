import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { lessonService, voiceService } from '../services/api';
import { speakText } from '../utils/tts';
import AppLayout from '../layouts/AppLayout';
import AudioRecorder from '../components/AudioRecorder';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  BookOpen, Layers, Type, CheckCircle2, Award, ArrowRight, Play, RefreshCw, Volume2, Sparkles, Check, X, Lock
} from 'lucide-react';

export default function LessonDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { t, language, lockLanguage, unlockLanguage, isLanguageLocked, lockedLanguage } = useLanguage();

  const [lesson, setLesson] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentStep, setCurrentStep] = useState(1); // 1: Reading, 2: Examples, 3: Vocab, 4: Quiz, 5: Voice, 6: Completed


  // Quiz State
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0);
  const [userAnswers, setUserAnswers] = useState({});
  const [questionEvaluated, setQuestionEvaluated] = useState({});
  const [quizAttemptResult, setQuizAttemptResult] = useState(null);
  const [startTime, setStartTime] = useState(Date.now());

  // Voice State
  const [voiceResult, setVoiceResult] = useState(null);

  useEffect(() => {
    lessonService.getLessonById(id)
      .then(res => {
        setLesson(res.data);
        setStartTime(Date.now());
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [id]);

  // Lock language while actively progressing through interactive lesson/quiz steps
  useEffect(() => {
    if (lesson && currentStep < 6 && !lesson.is_completed) {
      const lessonLang = lesson.language || user?.learning_language || language || 'English';
      lockLanguage(lessonLang, `Active Lesson & Quiz: ${lesson.title}`);
    }
    return () => {
      unlockLanguage();
    };
  }, [lesson, currentStep]);


  if (loading || !lesson) {
    return (
      <AppLayout>
        <div className="max-w-3xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-32" />
        </div>
      </AppLayout>
    );
  }

  const playSound = (text) => {
    speakText(text, user?.learning_language || language || 'English');
  };

  const currentQuestion = lesson.quizzes?.[currentQuestionIdx];

  const handleSelectOption = (opt) => {
    if (!currentQuestion) return;
    setUserAnswers(prev => ({
      ...prev,
      [currentQuestion.id]: opt
    }));
  };

  const handleEvaluateQuestion = () => {
    if (!currentQuestion || !userAnswers[currentQuestion.id]) return;
    setQuestionEvaluated(prev => ({
      ...prev,
      [currentQuestion.id]: true
    }));
  };

  const handleNextQuestion = async () => {
    if (!lesson.quizzes) return;
    if (currentQuestionIdx < lesson.quizzes.length - 1) {
      setCurrentQuestionIdx(prev => prev + 1);
    } else {
      // Finished all quiz questions -> Submit Attempt to Backend
      const formattedAnswers = lesson.quizzes.map(q => ({
        quiz_id: q.id,
        question_text: q.question,
        user_answer: userAnswers[q.id] || '',
        correct_answer: q.correct_answer
      }));

      const timeTaken = Math.max(1, Math.round((Date.now() - startTime) / 1000));
      try {
        const res = await lessonService.submitAttempt(lesson.id, formattedAnswers, timeTaken);
        setQuizAttemptResult(res.data);
      } catch (err) {
        console.error("Error submitting attempt:", err);
      }
    }
  };

  const handleVoiceCompleted = async (targetText, base64Audio, liveTranscript) => {
    try {
      const res = await voiceService.evaluateVoice(lesson.id, targetText, base64Audio, liveTranscript);
      setVoiceResult(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleFinishLesson = async () => {
    try {
      await lessonService.completeLesson(lesson.id);
      setLesson(prev => prev ? { ...prev, is_completed: true, status: 'completed' } : prev);
      unlockLanguage();
      setCurrentStep(6);
    } catch (err) {
      console.error(err);
      unlockLanguage();
      setCurrentStep(6);
    }
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-6 space-y-6">
        
        {/* Active Lesson Language Lock Banner */}
        {currentStep < 6 && !lesson.is_completed && (
          <div className="flex items-center justify-between gap-3 px-4 py-2 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-800 dark:text-amber-300 text-xs font-semibold shadow-sm animate-in fade-in">
            <div className="flex items-center gap-2">
              <Lock className="w-3.5 h-3.5 text-amber-500 shrink-0" />
              <span>
                {t('lessonLanguageLockedNotice') || `Active Lesson Session: Language is locked to ${lesson.language || language} until completed.`}
              </span>
            </div>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-700 dark:text-amber-300 uppercase font-extrabold tracking-wider">
              {t('languageLockedBadge') || 'Locked'}
            </span>
          </div>
        )}

        {/* Lesson Header Banner */}
        <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 uppercase tracking-wider">
                {lesson.category} • {t('level')} {lesson.level}
              </span>
              {lesson.is_completed && (
                <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-green-100 dark:bg-green-950 text-green-700 dark:text-green-400 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  {t('completed')}
                </span>
              )}
            </div>
            <h1 className="text-2xl font-bold text-slate-900 dark:text-white mt-1.5">{t(lesson.title)}</h1>
          </div>
          <div className="flex items-center gap-1 px-3 py-1.5 rounded-full bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-400 font-bold text-xs border border-amber-200 dark:border-amber-800/40">
            <Award className="w-4 h-4 text-amber-500" />
            <span>+{lesson.xp_reward} XP</span>
          </div>
        </div>


        {/* Step Flow Progress Bar */}
        <div className="flex items-center justify-between gap-1 text-[11px] font-semibold text-slate-500 dark:text-slate-400">
          <span className={currentStep >= 1 ? 'text-emerald-600 dark:text-emerald-400 font-bold' : ''}>1. {t('readingMaterialStep')}</span>
          <span>→</span>
          <span className={currentStep >= 2 ? 'text-emerald-600 dark:text-emerald-400 font-bold' : ''}>2. {t('examplesStep')}</span>
          <span>→</span>
          <span className={currentStep >= 3 ? 'text-emerald-600 dark:text-emerald-400 font-bold' : ''}>3. {t('vocabStep')}</span>
          <span>→</span>
          <span className={currentStep >= 4 ? 'text-emerald-600 dark:text-emerald-400 font-bold' : ''}>4. {t('quizStep')}</span>
          <span>→</span>
          <span className={currentStep >= 5 ? 'text-emerald-600 dark:text-emerald-400 font-bold' : ''}>5. {t('voiceStep')}</span>
        </div>

        {/* STEP 1: READING MATERIAL */}
        {currentStep === 1 && (
          <div className="p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <BookOpen className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('readingMaterialStep')}
            </h3>

            <div className="p-6 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-base leading-relaxed font-medium text-slate-800 dark:text-slate-200">
              {lesson.reading_material || "Welcome to this reading lesson. Read the sentences carefully out loud."}
            </div>

            <button
              onClick={() => setCurrentStep(2)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2 shadow-sm transition-all"
            >
              {t('continueToExamples')} <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* STEP 2: EXAMPLES */}
        {currentStep === 2 && (
          <div className="p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Layers className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('examplesStep')}
            </h3>

            <div className="space-y-4">
              {lesson.examples?.map((ex, i) => (
                <div key={i} className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-1 flex items-center justify-between">
                  <div>
                    <p className="font-bold text-lg text-slate-900 dark:text-white">{ex.text}</p>
                    <p className="text-sm text-emerald-600 dark:text-emerald-400 font-medium">{ex.translation}</p>
                  </div>
                  <button
                    onClick={() => playSound(ex.text)}
                    className="p-2.5 rounded-xl bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 hover:scale-105 active:scale-95 transition-all"
                    title={t('listenTarget')}
                  >
                    <Volume2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>

            <button
              onClick={() => setCurrentStep(3)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2 shadow-sm transition-all"
            >
              {t('continueToVocab')} <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* STEP 3: VOCABULARY CARDS */}
        {currentStep === 3 && (
          <div className="p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Type className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
              {t('vocabStep')}
            </h3>

            <div className="grid sm:grid-cols-2 gap-4">
              {lesson.vocabulary_cards?.map((card, idx) => (
                <div key={idx} className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-2">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xl font-extrabold text-slate-900 dark:text-white">{card.word}</h4>
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-semibold">{card.translation}</span>
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-400"><strong>{t('vocabMeaning')}:</strong> {card.meaning}</p>
                  <p className="text-xs text-slate-500 italic">"{card.example}"</p>
                </div>
              ))}
            </div>

            <button
              onClick={() => setCurrentStep(4)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2 shadow-sm transition-all"
            >
              {t('continueToQuiz')} <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* STEP 4: INTERACTIVE ALPHABET & SOUNDS QUIZ */}
        {currentStep === 4 && (
          <div className="p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6 animate-in fade-in">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-4">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
                {t('quizStep')}
              </h3>
              {lesson.quizzes && (
                <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 px-3 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60">
                  {t('question')} {Math.min(currentQuestionIdx + 1, lesson.quizzes.length)} {t('of')} {lesson.quizzes.length}
                </span>
              )}
            </div>

            {lesson.quizzes && lesson.quizzes.length > 0 && currentQuestion ? (
              <div className="space-y-6">
                
                {/* Question Title & Sound Play Button */}
                <div className="p-5 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-3">
                  <p className="font-bold text-lg text-slate-900 dark:text-white flex items-center gap-2">
                    {currentQuestion.question}
                  </p>
                  
                  {/* Sound Trigger */}
                  {(currentQuestion.quiz_type === 'sound' || currentQuestion.question.includes('🔊') || currentQuestion.question.includes('sound')) && (
                    <button
                      onClick={() => playSound(currentQuestion.question.includes('Apple') ? 'A' : currentQuestion.question.includes('Book') ? 'B' : currentQuestion.correct_answer)}
                      className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm flex items-center gap-2 shadow-sm transition-all hover:scale-105 active:scale-95"
                    >
                      <Volume2 className="w-4 h-4" /> {t('listenSound')}
                    </button>
                  )}
                </div>

                {/* Options Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {currentQuestion.options?.map((opt, i) => {
                    const isSelected = userAnswers[currentQuestion.id] === opt;
                    const isEvaluated = questionEvaluated[currentQuestion.id];
                    const isCorrect = opt.trim().toLowerCase() === currentQuestion.correct_answer.trim().toLowerCase();

                    let optionStyle = "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 text-slate-900 dark:text-white hover:bg-slate-50 dark:hover:bg-slate-800";
                    if (isSelected) {
                      optionStyle = "border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 font-bold text-emerald-900 dark:text-emerald-300 ring-2 ring-emerald-500/30";
                    }
                    if (isEvaluated) {
                      if (isCorrect) {
                        optionStyle = "border-green-500 bg-green-50 dark:bg-green-950/60 text-green-800 dark:text-green-300 font-bold";
                      } else if (isSelected) {
                        optionStyle = "border-red-500 bg-red-50 dark:bg-red-950/60 text-red-800 dark:text-red-300 font-bold";
                      }
                    }

                    return (
                      <button
                        key={i}
                        onClick={() => !isEvaluated && handleSelectOption(opt)}
                        disabled={isEvaluated}
                        className={`p-4 rounded-xl border text-base font-semibold text-left transition-all flex items-center justify-between ${optionStyle}`}
                      >
                        <span>{opt}</span>
                        {isEvaluated && isCorrect && <Check className="w-5 h-5 text-green-600 shrink-0" />}
                        {isEvaluated && isSelected && !isCorrect && <X className="w-5 h-5 text-red-600 shrink-0" />}
                      </button>
                    );
                  })}
                </div>

                {/* Evaluation Feedback */}
                {questionEvaluated[currentQuestion.id] && (
                  <div className={`p-4 rounded-xl border text-sm font-semibold space-y-1 animate-in fade-in ${
                    userAnswers[currentQuestion.id]?.trim().toLowerCase() === currentQuestion.correct_answer.trim().toLowerCase()
                      ? 'bg-green-50 dark:bg-green-950/60 border-green-200 text-green-800 dark:text-green-300'
                      : 'bg-red-50 dark:bg-red-950/60 border-red-200 text-red-800 dark:text-red-300'
                  }`}>
                    <p className="font-bold">
                      {userAnswers[currentQuestion.id]?.trim().toLowerCase() === currentQuestion.correct_answer.trim().toLowerCase()
                        ? `✓ ${t('correctAnswerAlert')}`
                        : `✗ ${t('incorrectAnswerAlert')} ${currentQuestion.correct_answer}`}
                    </p>
                    {currentQuestion.explanation && (
                      <p className="text-xs opacity-90 font-normal">{currentQuestion.explanation}</p>
                    )}
                  </div>
                )}

                {/* Action Buttons */}
                {!questionEvaluated[currentQuestion.id] ? (
                  <button
                    onClick={handleEvaluateQuestion}
                    disabled={!userAnswers[currentQuestion.id]}
                    className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold disabled:opacity-50 shadow-sm transition-all"
                  >
                    {t('checkAnswerBtn')}
                  </button>
                ) : (
                  <button
                    onClick={handleNextQuestion}
                    className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2 shadow-sm transition-all"
                  >
                    {currentQuestionIdx < lesson.quizzes.length - 1 ? t('nextQuestion') : t('finishQuizResults')} <ArrowRight className="w-4 h-4" />
                  </button>
                )}

              </div>
            ) : (
              <button
                onClick={() => setCurrentStep(5)}
                className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold"
              >
                {t('proceedVoicePractice')} <ArrowRight className="w-4 h-4" />
              </button>
            )}

            {/* Quiz Attempt Summary Card */}
            {quizAttemptResult && (
              <div className="p-6 rounded-2xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800/40 space-y-4 text-center animate-in zoom-in-95">
                <h4 className="text-xl font-bold text-slate-900 dark:text-white">{t('quizCompletedSummary')}</h4>
                <div className="flex items-center justify-center gap-6 text-sm font-semibold text-slate-700 dark:text-slate-300">
                  <div>
                    <span className="block text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{quizAttemptResult.correct_count} / {quizAttemptResult.results?.length || lesson.quizzes?.length}</span>
                    <span className="text-xs text-slate-500">{t('correctAnswersCount')}</span>
                  </div>
                  <div className="h-8 w-px bg-slate-300 dark:bg-slate-700" />
                  <div>
                    <span className="block text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{quizAttemptResult.percentage}%</span>
                    <span className="text-xs text-slate-500">{t('scorePercentage')}</span>
                  </div>
                  <div className="h-8 w-px bg-slate-300 dark:bg-slate-700" />
                  <div>
                    <span className="block text-2xl font-extrabold text-amber-500">+{quizAttemptResult.xp_earned} XP</span>
                    <span className="text-xs text-slate-500">{t('xpEarnedLabel')}</span>
                  </div>
                </div>

                <button
                  onClick={() => setCurrentStep(5)}
                  className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2 shadow-sm transition-all"
                >
                  {t('proceedVoicePractice')} <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            )}
          </div>
        )}

        {/* STEP 5: VOICE PRACTICE */}
        {currentStep === 5 && (
          <div className="space-y-6 animate-in fade-in">
            <AudioRecorder
              lessonId={lesson.id}
              targetText={lesson.examples?.[0]?.text || "Hello, my name is Aarav."}
              onComplete={handleVoiceCompleted}
            />

            {voiceResult && (
              <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-4 text-center">
                <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300 font-bold text-sm">
                  {t('pronunciationScore')}: {voiceResult.pronunciation_score}%
                </div>
                <p className="text-sm text-slate-700 dark:text-slate-300">{voiceResult.feedback}</p>
              </div>
            )}

            <button
              onClick={handleFinishLesson}
              className="w-full py-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              {t('claimRewardBtn')} <Award className="w-5 h-5" />
            </button>
          </div>
        )}

        {/* STEP 6: LESSON COMPLETED REWARD SCREEN */}
        {currentStep === 6 && (
          <div className="p-8 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm text-center space-y-6 animate-in zoom-in-95">
            <div className="w-20 h-20 rounded-full bg-gradient-to-tr from-emerald-600 to-teal-500 text-white flex items-center justify-center mx-auto shadow-lg shadow-emerald-500/30">
              <Award className="w-10 h-10" />
            </div>

            <div className="space-y-2">
              <h2 className="text-3xl font-extrabold text-slate-900 dark:text-white">{t('lessonCompletedTitle')}</h2>
              <p className="text-emerald-600 dark:text-emerald-400 font-bold text-xl">+{lesson.xp_reward} {t('claimedXpText')}</p>
            </div>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-4">
              <Link
                to="/lessons"
                className="w-full sm:w-auto px-6 py-3 rounded-xl border border-slate-200 dark:border-slate-700 text-sm font-semibold text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 text-center"
              >
                {t('backToLessons')}
              </Link>
              <Link
                to="/dashboard"
                className="w-full sm:w-auto px-8 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/20 text-center"
              >
                {t('returnToDashboard')}
              </Link>
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
