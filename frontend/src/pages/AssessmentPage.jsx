import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { assessmentService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import AudioRecorder from '../components/AudioRecorder';
import { 
  BookOpen, Edit3, Type, Volume2, Mic, CheckCircle2, ArrowRight, RefreshCw, Award 
} from 'lucide-react';

export default function AssessmentPage() {
  const { user, markOnboarded } = useAuth();
  const navigate = useNavigate();

  const [activeTab, setActiveTab] = useState('reading');
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);

  // Form State
  const [readingAns, setReadingAns] = useState('');
  const [writingResp, setWritingResp] = useState('');
  const [vocabAns, setVocabAns] = useState({});
  const [listeningAns, setListeningAns] = useState('');
  const [speakingTranscript, setSpeakingTranscript] = useState('');
  const [pronunciationScore, setPronunciationScore] = useState(85.0);

  const targetLang = user?.learning_language || 'English';

  const sections = [
    { id: 'reading', label: '1. Reading', icon: BookOpen },
    { id: 'writing', label: '2. Writing', icon: Edit3 },
    { id: 'vocabulary', label: '3. Vocabulary', icon: Type },
    { id: 'listening', label: '4. Listening', icon: Volume2 },
    { id: 'speaking', label: '5. Speaking & Voice', icon: Mic },
  ];

  const handleVoiceRecorded = async (targetText, base64Audio, liveTranscript) => {
    setSpeakingTranscript(liveTranscript || targetText);
    try {
      const res = await voiceService.evaluateVoice(null, targetText, base64Audio, liveTranscript);
      if (res.data && res.data.pronunciation_score) {
        setPronunciationScore(res.data.pronunciation_score);
      }
    } catch (err) {
      console.error("Voice evaluation error:", err);
    }
  };

  const handleSubmitAssessment = async () => {
    setSubmitting(true);
    try {
      const payload = {
        target_language: targetLang,
        reading_answers: { q1: readingAns },
        writing_response: writingResp,
        vocabulary_answers: vocabAns,
        listening_answers: { q1: listeningAns },
        speaking_transcript: speakingTranscript,
        pronunciation_score_input: pronunciationScore
      };

      const res = await assessmentService.submitAssessment(payload);
      setResult(res.data);
      markOnboarded(res.data.assigned_level);
    } catch (err) {
      console.error("Assessment submission error:", err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-6 space-y-6">
        
        {/* Title Banner */}
        <div className="text-center space-y-2">
          <h1 className="text-3xl font-extrabold text-gray-900 dark:text-white">
            Initial Literacy Assessment ({targetLang})
          </h1>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Complete the sections below to establish your personalized starting level.
          </p>
        </div>

        {!result ? (
          <div className="claude-card p-6 sm:p-8 space-y-8">
            
            {/* Section Tab Bar */}
            <div className="flex overflow-x-auto gap-2 pb-2 border-b border-gray-100 dark:border-zinc-800">
              {sections.map((sec) => {
                const Icon = sec.icon;
                const active = activeTab === sec.id;
                return (
                  <button
                    key={sec.id}
                    onClick={() => setActiveTab(sec.id)}
                    className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all ${
                      active
                        ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/20'
                        : 'bg-gray-100 dark:bg-zinc-800 text-gray-600 dark:text-gray-300 hover:bg-gray-200'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    {sec.label}
                  </button>
                );
              })}
            </div>

            {/* SECTION 1: READING */}
            {activeTab === 'reading' && (
              <div className="space-y-6 animate-in fade-in">
                <div className="p-4 rounded-xl bg-gray-50 dark:bg-zinc-800/60 border border-gray-200/60 dark:border-zinc-700/60 space-y-2">
                  <p className="text-xs uppercase font-semibold text-emerald-600 dark:text-emerald-400">Reading Passage</p>
                  <p className="text-base font-medium text-gray-800 dark:text-gray-200 leading-relaxed">
                    "Aarav wakes up at 6:00 AM every morning. He drinks a warm glass of water, reads a daily news passage, and walks to his community workshop."
                  </p>
                </div>

                <div className="space-y-3">
                  <label className="block text-sm font-semibold text-gray-900 dark:text-white">
                    Question: Why does Aarav wake up early every morning?
                  </label>
                  {[
                    "To read a passage and walk to his workshop",
                    "To watch television all day",
                    "To travel to another country",
                    "To sleep longer in bed"
                  ].map((opt, i) => (
                    <button
                      key={i}
                      onClick={() => setReadingAns(opt)}
                      className={`w-full text-left p-3.5 rounded-xl border text-sm transition-all ${
                        readingAns === opt
                          ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 font-semibold'
                          : 'border-gray-200 dark:border-zinc-800 hover:bg-gray-50 dark:hover:bg-zinc-800'
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                </div>

                <button
                  onClick={() => setActiveTab('writing')}
                  className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
                >
                  Next: Writing Section <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            )}

            {/* SECTION 2: WRITING */}
            {activeTab === 'writing' && (
              <div className="space-y-6 animate-in fade-in">
                <div className="space-y-2">
                  <label className="block text-sm font-semibold text-gray-900 dark:text-white">
                    Writing Prompt: Write 1 or 2 simple sentences introducing yourself in {targetLang}.
                  </label>
                  <textarea
                    rows={4}
                    value={writingResp}
                    onChange={(e) => setWritingResp(e.target.value)}
                    placeholder="e.g. My name is Aarav. I want to learn reading and writing."
                    className="w-full p-4 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-200 dark:border-zinc-700 text-sm focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
                  />
                </div>

                <button
                  onClick={() => setActiveTab('vocabulary')}
                  className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
                >
                  Next: Vocabulary Section <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            )}

            {/* SECTION 3: VOCABULARY */}
            {activeTab === 'vocabulary' && (
              <div className="space-y-6 animate-in fade-in">
                <div className="space-y-3">
                  <label className="block text-sm font-semibold text-gray-900 dark:text-white">
                    Select the word that means "a bound set of printed pages for reading":
                  </label>
                  {["Book", "Table", "Bicycle", "Water"].map((word, idx) => (
                    <button
                      key={idx}
                      onClick={() => setVocabAns({ ...vocabAns, q1: word })}
                      className={`w-full text-left p-3.5 rounded-xl border text-sm transition-all ${
                        vocabAns.q1 === word
                          ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 font-semibold'
                          : 'border-gray-200 dark:border-zinc-800 hover:bg-gray-50 dark:hover:bg-zinc-800'
                      }`}
                    >
                      {word}
                    </button>
                  ))}
                </div>

                <button
                  onClick={() => setActiveTab('listening')}
                  className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
                >
                  Next: Listening Section <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            )}

            {/* SECTION 4: LISTENING */}
            {activeTab === 'listening' && (
              <div className="space-y-6 animate-in fade-in">
                <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 dark:border-emerald-900/40 space-y-2 text-center">
                  <p className="text-xs uppercase font-semibold text-emerald-600">Simulated Audio Prompt</p>
                  <p className="text-lg font-bold text-gray-900 dark:text-white">"Welcome to Sahaayak AI Literacy Platform."</p>
                </div>

                <div className="space-y-3">
                  <label className="block text-sm font-semibold text-gray-900 dark:text-white">
                    What greeting phrase was spoken?
                  </label>
                  {["Welcome to Sahaayak", "Goodbye my friend", "Good morning doctor", "See you tomorrow"].map((opt, i) => (
                    <button
                      key={i}
                      onClick={() => setListeningAns(opt)}
                      className={`w-full text-left p-3.5 rounded-xl border text-sm transition-all ${
                        listeningAns === opt
                          ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 font-semibold'
                          : 'border-gray-200 dark:border-zinc-800 hover:bg-gray-50 dark:hover:bg-zinc-800'
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                </div>

                <button
                  onClick={() => setActiveTab('speaking')}
                  className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-2"
                >
                  Next: Speaking & Voice Practice <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            )}

            {/* SECTION 5: SPEAKING */}
            {activeTab === 'speaking' && (
              <div className="space-y-6 animate-in fade-in">
                <AudioRecorder
                  targetText="I am excited to learn with Sahaayak."
                  onComplete={handleVoiceRecorded}
                />

                <button
                  onClick={handleSubmitAssessment}
                  disabled={submitting}
                  className="w-full py-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
                >
                  {submitting ? (
                    <>
                      <RefreshCw className="w-5 h-5 animate-spin" />
                      Calculating Assessment Tier & Generating Learning Path...
                    </>
                  ) : (
                    <>
                      <CheckCircle2 className="w-5 h-5" />
                      Submit Assessment & Get Placement
                    </>
                  )}
                </button>
              </div>
            )}

          </div>
        ) : (
          /* ASSESSMENT RESULT DISPLAY */
          <div className="claude-card p-8 text-center space-y-8 animate-in zoom-in-95">
            <div className="w-20 h-20 rounded-full bg-emerald-100 dark:bg-emerald-950/80 text-emerald-600 dark:text-emerald-400 flex items-center justify-center mx-auto shadow-inner">
              <Award className="w-10 h-10" />
            </div>

            <div className="space-y-2">
              <h2 className="text-3xl font-extrabold text-gray-900 dark:text-white">
                Assessment Completed!
              </h2>
              <p className="text-gray-600 dark:text-gray-400">
                Here is your calculated proficiency score & tier placement:
              </p>
            </div>

            {/* Score & Tier Badge */}
            <div className="p-6 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-500 text-white space-y-2 max-w-sm mx-auto shadow-lg shadow-emerald-500/25">
              <p className="text-xs uppercase tracking-wider font-semibold opacity-90">Calculated Overall Score</p>
              <h3 className="text-5xl font-black">{result.total_score} <span className="text-xl font-normal opacity-80">/ 100</span></h3>
              <div className="pt-2">
                <span className="px-4 py-1.5 rounded-full bg-white/20 text-white font-bold text-sm backdrop-blur-md">
                  Assigned Tier: {result.assigned_level}
                </span>
              </div>
            </div>

            {/* Section Breakdown Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-left max-w-lg mx-auto">
              <div className="p-3.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700">
                <p className="text-xs text-gray-500">Reading</p>
                <p className="font-bold text-base text-gray-900 dark:text-white">{result.reading_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700">
                <p className="text-xs text-gray-500">Writing</p>
                <p className="font-bold text-base text-gray-900 dark:text-white">{result.writing_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700">
                <p className="text-xs text-gray-500">Vocabulary</p>
                <p className="font-bold text-base text-gray-900 dark:text-white">{result.vocabulary_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700">
                <p className="text-xs text-gray-500">Listening</p>
                <p className="font-bold text-base text-gray-900 dark:text-white">{result.listening_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700">
                <p className="text-xs text-gray-500">Speaking</p>
                <p className="font-bold text-base text-gray-900 dark:text-white">{result.speaking_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-gray-50 dark:bg-zinc-800 border border-gray-100 dark:border-zinc-700">
                <p className="text-xs text-gray-500">Pronunciation</p>
                <p className="font-bold text-base text-gray-900 dark:text-white">{result.pronunciation_score}%</p>
              </div>
            </div>

            <button
              onClick={() => navigate('/dashboard')}
              className="w-full max-w-sm mx-auto py-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
            >
              Go to Your Personal Dashboard
              <ArrowRight className="w-5 h-5" />
            </button>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
