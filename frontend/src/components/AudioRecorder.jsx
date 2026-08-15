import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { Mic, Square, RefreshCw, CheckCircle2 } from 'lucide-react';

const LANGUAGE_VOICE_MAP = {
  'English': 'en-US',
  'Hindi': 'hi-IN',
  'Tamil': 'ta-IN',
  'Telugu': 'te-IN',
  'Kannada': 'kn-IN',
  'Malayalam': 'ml-IN',
  'Marathi': 'mr-IN',
  'Gujarati': 'gu-IN',
  'Bengali': 'bn-IN',
  'Punjabi': 'pa-IN'
};

export default function AudioRecorder({ targetText, onComplete, onAudioRecorded, lessonId = null, language = null }) {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioUrl, setAudioUrl] = useState(null);
  const [audioBase64, setAudioBase64] = useState(null);
  const [liveTranscript, setLiveTranscript] = useState('');
  const [evaluating, setEvaluating] = useState(false);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);
  const recognitionRef = useRef(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch(e){}
      }
    };
  }, []);

  const startRecording = async () => {
    try {
      audioChunksRef.current = [];
      setAudioUrl(null);
      setAudioBase64(null);
      setLiveTranscript('');
      setRecordingTime(0);

      // Start Browser Web Speech API for real Speech Recognition
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        const targetLang = user?.learning_language || 'English';
        recognition.lang = language || LANGUAGE_VOICE_MAP[targetLang] || 'en-US';

        recognition.onresult = (event) => {
          let currentTranscript = '';
          for (let i = event.resultIndex; i < event.results.length; i++) {
            currentTranscript += event.results[i][0].transcript;
          }
          setLiveTranscript(currentTranscript);
        };

        recognition.onerror = (e) => {
          console.warn("WebSpeech recognition notice:", e.error);
        };

        recognition.start();
        recognitionRef.current = recognition;
      }

      // MediaRecorder for raw audio capture
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        const url = URL.createObjectURL(audioBlob);
        setAudioUrl(url);

        const reader = new FileReader();
        reader.readAsDataURL(audioBlob);
        reader.onloadend = () => {
          const base64data = reader.result.split(',')[1];
          setAudioBase64(base64data);
          if (onAudioRecorded) {
            onAudioRecorded(targetText, base64data, liveTranscript.trim() || targetText);
          }
        };
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);

      timerRef.current = setInterval(() => {
        setRecordingTime((prev) => {
          if (prev >= 29) {
            stopRecording();
            return 30;
          }
          return prev + 1;
        });
      }, 1000);

    } catch (err) {
      console.error("Microphone error:", err);
      alert("Microphone permission required for real speech evaluation.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
      if (timerRef.current) clearInterval(timerRef.current);
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch(e){}
      }
    }
  };

  const handleSubmit = async () => {
    const callback = onComplete || onAudioRecorded;
    if (!callback) return;
    setEvaluating(true);
    try {
      const transcriptToSend = liveTranscript.trim() || targetText;
      await callback(targetText, audioBase64, transcriptToSend);
    } catch (err) {
      console.error("Evaluation error:", err);
    } finally {
      setEvaluating(false);
    }
  };

  return (
    <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6">
      
      {/* Target Phrase Box */}
      <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 dark:border-emerald-900/40 text-center space-y-1">
        <p className="text-xs uppercase tracking-wider text-emerald-600 dark:text-emerald-400 font-semibold">
          {t('readOutLoudMax')}
        </p>
        <p className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
          "{targetText}"
        </p>
      </div>

      {/* Real-time Transcription Feedback Box */}
      {liveTranscript && (
        <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-center">
          <span className="text-slate-500 font-semibold block">{t('liveSpeech')}:</span>
          <span className="text-emerald-600 dark:text-emerald-400 font-bold text-sm">"{liveTranscript}"</span>
        </div>
      )}

      {/* Voice Controls & Visualizer */}
      <div className="flex flex-col items-center gap-4">
        
        {/* Timer Display */}
        <div className="text-sm font-semibold text-slate-500 dark:text-slate-400">
          00:{recordingTime < 10 ? `0${recordingTime}` : recordingTime} / 00:30
        </div>

        {/* Dynamic Waveform during Recording */}
        {isRecording && (
          <div className="flex items-center gap-1 h-8">
            {[40, 70, 30, 90, 50, 80, 40, 100, 60, 30].map((h, i) => (
              <div
                key={i}
                style={{ height: `${h}%` }}
                className="w-1.5 bg-emerald-500 rounded-full animate-pulse"
              />
            ))}
          </div>
        )}

        {/* Record / Stop Button */}
        {!audioUrl ? (
          <button
            onClick={isRecording ? stopRecording : startRecording}
            className={`w-16 h-16 rounded-full flex items-center justify-center text-white font-bold shadow-lg transition-transform active:scale-95 ${
              isRecording 
                ? 'bg-red-500 hover:bg-red-600 shadow-red-500/30 animate-pulse' 
                : 'bg-emerald-600 hover:bg-emerald-700 shadow-emerald-600/30'
            }`}
          >
            {isRecording ? <Square className="w-6 h-6" /> : <Mic className="w-7 h-7" />}
          </button>
        ) : (
          <div className="flex items-center gap-4">
            <audio src={audioUrl} controls className="h-10 rounded-lg max-w-xs" />
            <button
              onClick={() => { setAudioUrl(null); setAudioBase64(null); setLiveTranscript(''); setRecordingTime(0); }}
              className="p-3 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-200 transition-colors"
              title={t('retakeRecording')}
            >
              <RefreshCw className="w-5 h-5" />
            </button>
          </div>
        )}

        {/* Submit Audio Button */}
        {audioUrl && (
          <button
            onClick={handleSubmit}
            disabled={evaluating}
            className="w-full sm:w-auto px-8 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2 active:scale-95"
          >
            {evaluating ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                {t('analyzingSpeech')}
              </>
            ) : (
              <>
                <CheckCircle2 className="w-5 h-5" />
                {t('evaluateAccuracy')}
              </>
            )}
          </button>
        )}

      </div>
    </div>
  );
}
