import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import api from '../services/api';
import { Mic, Square, ArrowLeft, Award, CheckCircle2 } from 'lucide-react';

const VoiceLearning = () => {
  const [lesson, setLesson] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [score, setScore] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const location = useLocation();

  const queryParams = new URLSearchParams(location.search);
  const lessonId = queryParams.get('lessonId');

  useEffect(() => {
    if (!lessonId) {
      navigate('/recommendations');
      return;
    }
    const fetchLesson = async () => {
      try {
        const res = await api.get(`/lessons/${lessonId}`);
        setLesson(res.data);
      } catch (err) {
        console.error('Failed to fetch lesson', err);
      } finally {
        setLoading(false);
      }
    };
    fetchLesson();
  }, [lessonId, navigate]);

  let recognition = null;
  if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US'; // Hardcoded for this demo, can be dynamic based on lesson language
  }

  const startRecording = () => {
    if (!recognition) return alert('Speech recognition not supported in your browser.');
    setIsRecording(true);
    setTranscript('');
    setScore(null);
    recognition.start();

    recognition.onresult = (event) => {
      let interimTranscript = '';
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          setTranscript((prev) => prev + event.results[i][0].transcript);
        } else {
          interimTranscript += event.results[i][0].transcript;
        }
      }
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error', event.error);
      setIsRecording(false);
    };
    
    recognition.onend = () => {
      setIsRecording(false);
    };
  };

  const stopRecording = () => {
    if (recognition) {
      recognition.stop();
      setIsRecording(false);
      calculateScore(transcript);
    }
  };

  // Order-aware sequence alignment score calculation
  const calculateScore = async (userSpeech) => {
    if (!lesson) return;
    const normalize = (txt) => (txt || '').replace(/[’‘“”]/g, "'").replace(/[.,!?'"\-—;:()[\]{}।॥\n\r\t/\\#@$%^&*_+~`=<>|]/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase();
    const normTarget = normalize(lesson.content);
    const normSpoken = normalize(userSpeech);

    let calculatedScore = 0;

    if (!normSpoken) {
      calculatedScore = 0;
    } else if (normTarget === normSpoken) {
      calculatedScore = 100;
    } else {
      const originalWords = normTarget.split(/\s+/).filter(Boolean);
      const spokenWords = normSpoken.split(/\s+/).filter(Boolean);
      const m = originalWords.length;
      const n = spokenWords.length;

      // Longest Common Subsequence in word order
      const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));
      for (let i = 1; i <= m; i++) {
        for (let j = 1; j <= n; j++) {
          if (originalWords[i - 1] === spokenWords[j - 1]) {
            dp[i][j] = dp[i - 1][j - 1] + 1;
          } else {
            dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
          }
        }
      }
      const lcsCount = dp[m][n];
      const bagMatches = originalWords.filter(tw => spokenWords.includes(tw)).length;

      if (lcsCount === 0 && bagMatches === 0) {
        calculatedScore = 0;
      } else {
        const orderRatio = bagMatches > 0 ? (lcsCount / bagMatches) : 0;
        const coverageRatio = bagMatches / Math.max(m, 1);
        const extraWordsCount = spokenWords.filter(sw => !originalWords.includes(sw)).length;
        const extraPenalty = Math.min(0.35, (extraWordsCount / Math.max(m, 1)) * 0.20);
        const rawScore = Math.max(0, (coverageRatio * (0.3 + 0.7 * Math.pow(orderRatio, 1.5)) - extraPenalty)) * 100;
        calculatedScore = rawScore < 10 ? 0 : Math.round(Math.min(100, rawScore));
      }
    }
      
    setScore(calculatedScore);

    // Save progress
    try {
      await api.post(`/lessons/${lesson.id}/complete`, { score: calculatedScore });
    } catch (err) {
      console.error('Failed to save progress', err);
    }
  };

  if (loading) return <div className="flex h-screen items-center justify-center text-white">Loading...</div>;

  return (
    <div className="min-h-screen bg-background text-gray-100 p-8 md:p-12">
      <button onClick={() => navigate('/recommendations')} className="flex items-center gap-2 text-gray-400 hover:text-white mb-8 transition-colors">
        <ArrowLeft className="w-5 h-5" /> Back to Recommendations
      </button>

      <div className="max-w-3xl mx-auto">
        <header className="mb-10 text-center">
          <span className="text-sm bg-primary/20 text-primary px-3 py-1 rounded-full uppercase tracking-wider font-semibold mb-4 inline-block">
            Voice Learning
          </span>
          <h1 className="text-3xl font-bold text-white mb-2">{lesson?.title}</h1>
          <p className="text-gray-400">Read the text below out loud to practice your pronunciation.</p>
        </header>

        <div className="card text-center py-12 px-8 mb-8 bg-surface/50 border border-white/10">
          <p className="text-2xl leading-relaxed font-medium text-white">
            "{lesson?.content}"
          </p>
        </div>

        <div className="flex flex-col items-center justify-center gap-6">
          {isRecording ? (
            <button 
              onClick={stopRecording}
              className="flex items-center gap-3 bg-red-500/20 text-red-400 border border-red-500/50 px-8 py-4 rounded-full text-lg font-bold hover:bg-red-500/30 transition-all animate-pulse"
            >
              <Square className="w-6 h-6 fill-current" /> Stop Recording
            </button>
          ) : (
            <button 
              onClick={startRecording}
              className="flex items-center gap-3 btn-primary px-8 py-4 rounded-full text-lg font-bold shadow-lg shadow-primary/30"
            >
              <Mic className="w-6 h-6" /> {score !== null ? 'Try Again' : 'Start Recording'}
            </button>
          )}

          {transcript && (
            <div className="w-full mt-8 p-6 bg-surface/30 rounded-xl border border-white/5">
              <h3 className="text-sm text-gray-400 uppercase tracking-wider mb-2 font-semibold">What we heard:</h3>
              <p className="text-gray-300 italic">"{transcript}"</p>
            </div>
          )}

          {score !== null && (
            <div className="w-full mt-4 p-8 bg-gradient-to-r from-primary/20 to-secondary/20 rounded-2xl border border-primary/30 flex flex-col items-center animate-in fade-in slide-in-from-bottom-4">
              <Award className="w-16 h-16 text-yellow-400 mb-4" />
              <h2 className="text-4xl font-extrabold text-white mb-2">{score}% Match</h2>
              <p className="text-gray-300 text-center mb-6">
                {score >= 80 ? "Excellent pronunciation! You're a natural." : 
                 score >= 50 ? "Good effort! Keep practicing to improve." : 
                 "Don't worry, keep trying! Practice makes perfect."}
              </p>
              
              <button 
                onClick={() => navigate('/dashboard')}
                className="flex items-center gap-2 bg-white text-background px-6 py-3 rounded-lg font-bold hover:bg-gray-200 transition-colors"
              >
                <CheckCircle2 className="w-5 h-5" /> Return to Dashboard
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default VoiceLearning;
