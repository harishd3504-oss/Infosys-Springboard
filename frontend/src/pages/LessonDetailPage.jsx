import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { lessonService, quizService, voiceService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import AudioRecorder from '../components/AudioRecorder';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  BookOpen, Layers, Type, CheckCircle2, Award, ArrowRight, Play, RefreshCw, Volume2, Sparkles 
} from 'lucide-react';

export default function LessonDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [lesson, setLesson] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentStep, setCurrentStep] = useState(1); // 1: Reading, 2: Examples, 3: Vocab, 4: Quiz, 5: Voice, 6: Completed

  // Quiz State
  const [selectedQuizAns, setSelectedQuizAns] = useState('');
  const [quizResult, setQuizResult] = useState(null);

  // Voice State
  const [voiceResult, setVoiceResult] = useState(null);

  useEffect(() => {
    lessonService.getLessonDetail(id)
      .then(res => setLesson(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading || !lesson) {
    return (
      <AppLayout>
        <div className="max-w-3xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-32" />
        </div>
      </AppLayout>
    );
  }

  const handleQuizSubmit = async () => {
    if (!selectedQuizAns || !lesson.quizzes?.length) return;
    try {
      const q = lesson.quizzes[0];
      const res = await quizService.submitAnswer(q.id, selectedQuizAns);
      setQuizResult(res.data);
    } catch (err) {
      console.error(err);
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
      setCurrentStep(6);
    } catch (err) {
      console.error(err);
      setCurrentStep(6);
    }
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-6 space-y-6">
        
        {/* Lesson Header Banner */}
        <div className="claude-card p-6 border-emerald-100 dark:border-emerald-950 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 uppercase tracking-wider">
              {lesson.category} • Level {lesson.level}
            </span>
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white mt-1.5">{lesson.title}</h1>
          </div>
          <div className="flex items-center gap-1 px-3 py-1.5 rounded-full bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-400 font-bold text-xs">
            <Award className="w-4 h-4 text-amber-500" />
            <span>+{lesson.xp_reward} XP</span>
          </div>
        </div>

        {/* Step Flow Progress Bar */}
        <div className="flex items-center justify-between gap-1 text-[11px] font-semibold text-gray-500">
          <span className={currentStep >= 1 ? 'text-emerald-600 font-bold' : ''}>1. Reading</span>
          <span>→</span>
          <span className={currentStep >= 2 ? 'text-emerald-600 font-bold' : ''}>2. Examples</span>
          <span>→</span>
          <span className={currentStep >= 3 ? 'text-emerald-600 font-bold' : ''}>3. Vocab Cards</span>
          <span>→</span>
          <span className={currentStep >= 4 ? 'text-emerald-600 font-bold' : ''}>4. Quiz</span>
          <span>→</span>
          <span className={currentStep >= 5 ? 'text-emerald-600 font-bold' : ''}>5. Voice Practice</span>
        </div>

        {/* STEP 1: READING MATERIAL */}
        {currentStep === 1 && (
          <div className="claude-card p-8 space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <BookOpen className="w-5 h-5 text-emerald-600" />
              Reading Material
            </h3>

            <div className="p-6 rounded-2xl bg-emerald-50/50 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900/40 text-base leading-relaxed font-medium text-gray-800 dark:text-gray-200">
              {lesson.reading_material || "Welcome to this reading lesson. Read the sentences carefully out loud."}
            </div>

            <button
              onClick={() => setCurrentStep(2)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
            >
              Continue to Practical Examples <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* STEP 2: EXAMPLES */}
        {currentStep === 2 && (
          <div className="claude-card p-8 space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Layers className="w-5 h-5 text-emerald-600" />
              Practical Examples
            </h3>

            <div className="space-y-4">
              {lesson.examples?.map((ex, i) => (
                <div key={i} className="p-4 rounded-xl bg-gray-50 dark:bg-zinc-800/80 border border-gray-100 dark:border-zinc-700 space-y-1">
                  <p className="font-bold text-lg text-gray-900 dark:text-white">{ex.text}</p>
                  <p className="text-sm text-emerald-700 dark:text-emerald-400 font-medium">{ex.translation}</p>
                </div>
              ))}
            </div>

            <button
              onClick={() => setCurrentStep(3)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
            >
              Continue to Vocabulary Cards <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* STEP 3: VOCABULARY CARDS */}
        {currentStep === 3 && (
          <div className="claude-card p-8 space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Type className="w-5 h-5 text-emerald-600" />
              Vocabulary Cards
            </h3>

            <div className="grid sm:grid-cols-2 gap-4">
              {lesson.vocabulary_cards?.map((card, idx) => (
                <div key={idx} className="p-5 rounded-2xl bg-gradient-to-br from-white to-emerald-50/40 dark:from-zinc-800 dark:to-emerald-950/20 border border-emerald-100 dark:border-emerald-900/40 space-y-2">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xl font-extrabold text-gray-900 dark:text-white">{card.word}</h4>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-semibold">{card.translation}</span>
                  </div>
                  <p className="text-xs text-gray-600 dark:text-gray-400"><strong>Meaning:</strong> {card.meaning}</p>
                  <p className="text-xs text-gray-500 italic">"{card.example}"</p>
                </div>
              ))}
            </div>

            <button
              onClick={() => setCurrentStep(4)}
              className="w-full py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
            >
              Continue to Practice Quiz <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* STEP 4: QUIZ */}
        {currentStep === 4 && (
          <div className="claude-card p-8 space-y-6 animate-in fade-in">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />
              Interactive Quiz Check
            </h3>

            {lesson.quizzes && lesson.quizzes.length > 0 ? (
              <div className="space-y-4">
                <p className="font-semibold text-gray-900 dark:text-white">{lesson.quizzes[0].question}</p>
                <div className="space-y-2">
                  {lesson.quizzes[0].options?.map((opt, i) => (
                    <button
                      key={i}
                      onClick={() => setSelectedQuizAns(opt)}
                      className={`w-full text-left p-3.5 rounded-xl border text-sm transition-all ${
                        selectedQuizAns === opt
                          ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 font-bold text-emerald-800 dark:text-emerald-300'
                          : 'border-gray-200 dark:border-zinc-800 hover:bg-gray-50'
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                </div>

                {!quizResult ? (
                  <button
                    onClick={handleQuizSubmit}
                    disabled={!selectedQuizAns}
                    className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold disabled:opacity-50"
                  >
                    Submit Quiz Answer
                  </button>
                ) : (
                  <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 space-y-2 text-center">
                    <p className="font-bold text-emerald-700 dark:text-emerald-400">
                      {quizResult.is_correct ? '🎉 Correct Answer! +10 XP' : 'Keep trying!'}
                    </p>
                    <button
                      onClick={() => setCurrentStep(5)}
                      className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
                    >
                      Continue to Voice Practice <ArrowRight className="w-4 h-4" />
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <button
                onClick={() => setCurrentStep(5)}
                className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold"
              >
                Proceed to Voice Practice <ArrowRight className="w-4 h-4" />
              </button>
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
              <div className="claude-card p-6 space-y-4 text-center">
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 font-bold text-sm">
                  Pronunciation Score: {voiceResult.pronunciation_score}%
                </div>
                <p className="text-sm text-gray-700 dark:text-gray-300">{voiceResult.feedback}</p>
              </div>
            )}

            <button
              onClick={handleFinishLesson}
              className="w-full py-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              Complete Lesson & Claim XP Reward <Award className="w-5 h-5" />
            </button>
          </div>
        )}

        {/* STEP 6: LESSON COMPLETED REWARD SCREEN */}
        {currentStep === 6 && (
          <div className="claude-card p-8 text-center space-y-6 animate-in zoom-in-95">
            <div className="w-20 h-20 rounded-full bg-gradient-to-tr from-emerald-600 to-teal-500 text-white flex items-center justify-center mx-auto shadow-lg shadow-emerald-500/30">
              <Award className="w-10 h-10" />
            </div>

            <div className="space-y-2">
              <h2 className="text-3xl font-extrabold text-gray-900 dark:text-white">Lesson Completed!</h2>
              <p className="text-emerald-600 dark:text-emerald-400 font-bold text-xl">+{lesson.xp_reward} XP Claimed!</p>
            </div>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-4">
              <Link
                to="/lessons"
                className="w-full sm:w-auto px-6 py-3 rounded-xl border border-gray-200 dark:border-zinc-700 text-sm font-semibold text-gray-700 dark:text-gray-300 hover:bg-gray-50 text-center"
              >
                Back to Lessons Catalog
              </Link>
              <Link
                to="/dashboard"
                className="w-full sm:w-auto px-8 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/20 text-center"
              >
                Return to Dashboard
              </Link>
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
