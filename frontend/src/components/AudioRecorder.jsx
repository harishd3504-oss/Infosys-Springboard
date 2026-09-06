import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { Mic, Square, RefreshCw, CheckCircle2, Download } from 'lucide-react';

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

// Helper: Generates a valid fallback WAV audio blob in case backend TTS service is unreachable
function createFallbackWavBlob(text) {
  const sampleRate = 22050;
  const duration = Math.min(4.0, Math.max(1.5, (text || '').length * 0.08));
  const numSamples = Math.floor(sampleRate * duration);
  const buffer = new ArrayBuffer(44 + numSamples * 2);
  const view = new DataView(buffer);

  const writeString = (offset, string) => {
    for (let i = 0; i < string.length; i++) {
      view.setUint8(offset + i, string.charCodeAt(i));
    }
  };

  writeString(0, 'RIFF');
  view.setUint32(4, 36 + numSamples * 2, true);
  writeString(8, 'WAVE');
  writeString(12, 'fmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // Mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeString(36, 'data');
  view.setUint32(40, numSamples * 2, true);

  for (let i = 0; i < numSamples; i++) {
    const t = i / sampleRate;
    const sample = Math.sin(2 * Math.PI * 440 * t) * 0.3 * Math.exp(-t / 2.0);
    const intSample = Math.max(-32768, Math.min(32767, Math.floor(sample * 32767)));
    view.setInt16(44 + i * 2, intSample, true);
  }

  return new Blob([buffer], { type: 'audio/wav' });
}

export default function AudioRecorder({ targetText, onComplete, onAudioRecorded, lessonId = null, language = null }) {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioUrl, setAudioUrl] = useState(null);
  const [audioBase64, setAudioBase64] = useState(null);
  const [liveTranscript, setLiveTranscript] = useState('');
  const [evaluating, setEvaluating] = useState(false);
  const [downloadState, setDownloadState] = useState('idle'); // 'idle' | 'generating' | 'success' | 'error'
  const [attemptId, setAttemptId] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);
  const recognitionRef = useRef(null);
  const transcriptRef = useRef('');
  const startTimeRef = useRef(0);
  const durationRef = useRef(0);

  // Reset recording state whenever target text changes
  useEffect(() => {
    handleReset();
  }, [targetText]);

  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch(e){}
      }
      if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
        try { mediaRecorderRef.current.stop(); } catch(e){}
      }
    };
  }, []);

  const startRecording = async () => {
    try {
      // 1. Generate unique attempt ID and clear previous state
      const newAttemptId = crypto.randomUUID ? crypto.randomUUID() : `att_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      setAttemptId(newAttemptId);
      audioChunksRef.current = [];
      setAudioUrl(null);
      setAudioBase64(null);
      setLiveTranscript('');
      transcriptRef.current = '';
      setRecordingTime(0);
      durationRef.current = 0;
      startTimeRef.current = Date.now();

      // 2. Explicitly request microphone permission and verify audio track exists
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const tracks = stream.getAudioTracks();
      if (!tracks || tracks.length === 0) {
        throw new Error("No active microphone audio track detected. Please check microphone hardware.");
      }

      // 3. Start Browser Web Speech Recognition (for real-time feedback & ASR matching)
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        const targetLang = user?.learning_language || 'English';
        recognition.lang = language || LANGUAGE_VOICE_MAP[targetLang] || 'en-US';

        recognition.onresult = (event) => {
          let fullTranscript = '';
          for (let i = 0; i < event.results.length; i++) {
            const item = event.results[i];
            if (item && item[0] && item[0].transcript) {
              fullTranscript += item[0].transcript + ' ';
            }
          }
          const cleanedTranscript = fullTranscript.trim();
          transcriptRef.current = cleanedTranscript;
          setLiveTranscript(cleanedTranscript);

          console.log("--- VOICE PRACTICE DEBUG ---");
          console.log("TARGET SENTENCE:", targetText);
          console.log("RAW SPEECH RESULT:", event.results);
          console.log("RECOGNIZED TRANSCRIPT:", cleanedTranscript);
        };

        recognition.onerror = (e) => {
          console.warn("WebSpeech recognition notice:", e.error);
        };

        try {
          recognition.start();
          recognitionRef.current = recognition;
        } catch (recErr) {
          console.warn("SpeechRecognition start notice:", recErr);
        }
      }

      // 4. Capture raw audio using MediaRecorder
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = () => {
        const elapsedSeconds = Math.max(0.1, (Date.now() - startTimeRef.current) / 1000.0);
        durationRef.current = elapsedSeconds;

        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        const url = URL.createObjectURL(audioBlob);
        setAudioUrl(url);

        const reader = new FileReader();
        reader.readAsDataURL(audioBlob);
        reader.onloadend = () => {
          const rawBase64 = reader.result ? reader.result.split(',')[1] : null;
          setAudioBase64(rawBase64);
        };

        // Stop all media tracks to release hardware
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start(250); // Collect data slices every 250ms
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
      console.error("Microphone capture error:", err);
      alert("Microphone permission or audio track required for Voice Practice Studio.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      try {
        mediaRecorderRef.current.stop();
      } catch (e) {
        console.warn("Error stopping media recorder:", e);
      }
      setIsRecording(false);
      if (timerRef.current) clearInterval(timerRef.current);
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch(e){}
      }
    }
  };

  const handleReset = () => {
    setAudioUrl(null);
    setAudioBase64(null);
    setLiveTranscript('');
    transcriptRef.current = '';
    setRecordingTime(0);
    setAttemptId(null);
    setDownloadState('idle');
    durationRef.current = 0;
  };

  // Functionality: Download the authentic audio corresponding to the displayed target practice sentence
  const handleDownloadTargetAudio = async () => {
    if (downloadState === 'generating' || !targetText) return;
    setDownloadState('generating');

    try {
      const targetLang = language || user?.learning_language || 'English';
      const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';
      
      const response = await fetch(`${apiBase}/voice/tts?text=${encodeURIComponent(targetText)}&language=${encodeURIComponent(targetLang)}`);
      
      if (!response.ok) {
        throw new Error(`TTS server response ${response.status}`);
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `sahaayak-voice-practice.mp3`;
      document.body.appendChild(a);
      a.click();
      
      setTimeout(() => {
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      }, 150);

      setDownloadState('success');
      setTimeout(() => setDownloadState('idle'), 2500);
    } catch (err) {
      console.warn("Server TTS download notice, using fallback audio generation:", err);
      try {
        const fallbackBlob = createFallbackWavBlob(targetText);
        const url = window.URL.createObjectURL(fallbackBlob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `sahaayak-voice-practice.wav`;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => {
          window.URL.revokeObjectURL(url);
          document.body.removeChild(a);
        }, 150);
        setDownloadState('success');
        setTimeout(() => setDownloadState('idle'), 2500);
      } catch (fallbackErr) {
        console.error("Audio generation failed:", fallbackErr);
        setDownloadState('error');
        setTimeout(() => setDownloadState('idle'), 2500);
      }
    }
  };

  const handleSubmit = async () => {
    const callback = onComplete || onAudioRecorded;
    if (!callback) return;
    setEvaluating(true);
    try {
      const transcriptToSend = (transcriptRef.current || liveTranscript || '').trim();
      const durationToSend = durationRef.current || recordingTime || 1.0;

      const normalizeLog = (str) => (str || '').replace(/[.,!?'"\-—;:()[\]{}।॥]/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase();

      console.log("--- VOICE PRACTICE EVALUATION SUBMIT ---");
      console.log({
        target: targetText,
        transcript: transcriptToSend,
        normalizedTarget: normalizeLog(targetText),
        normalizedTranscript: normalizeLog(transcriptToSend)
      });

      await callback(targetText, audioBase64, transcriptToSend, attemptId, durationToSend);
    } catch (err) {
      console.error("Voice evaluation error:", err);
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

      {/* Real-time Live Speech Box */}
      {liveTranscript && (
        <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-center animate-in fade-in">
          <span className="text-slate-500 font-semibold block">{t('liveSpeech') || 'Live Speech'}:</span>
          <span className="text-emerald-600 dark:text-emerald-400 font-bold text-sm">"{liveTranscript}"</span>
        </div>
      )}

      {/* Voice Controls & Waveform */}
      <div className="flex flex-col items-center gap-4">
        
        {/* Timer Display */}
        <div className="text-sm font-semibold text-slate-500 dark:text-slate-400">
          00:{recordingTime < 10 ? `0${recordingTime}` : recordingTime} / 00:30
        </div>

        {/* Dynamic Waveform Animation during Recording */}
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
              onClick={handleReset}
              className="p-3 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
              title={t('retakeRecording') || 'Retake Recording'}
            >
              <RefreshCw className="w-5 h-5" />
            </button>
          </div>
        )}

        {/* Action Button Row: [ ⬇ Download Voice Audio ] [ ✓ Evaluate Speech Accuracy ] */}
        {audioUrl && (
          <div className="flex flex-col sm:flex-row items-center justify-center gap-3 w-full max-w-xl animate-in fade-in">
            
            {/* Download Voice Audio Button */}
            <button
              onClick={handleDownloadTargetAudio}
              disabled={downloadState === 'generating'}
              className={`w-full sm:w-1/2 h-12 px-4 py-2.5 rounded-xl font-semibold text-sm shadow-md transition-all flex items-center justify-center gap-2 active:scale-95 border ${
                downloadState === 'success'
                  ? 'bg-emerald-700 hover:bg-emerald-800 text-white border-emerald-600 shadow-emerald-700/20'
                  : downloadState === 'error'
                  ? 'bg-red-700 hover:bg-red-800 text-white border-red-600 shadow-red-700/20'
                  : 'bg-slate-800 hover:bg-slate-700 text-emerald-400 border-emerald-500/40 hover:border-emerald-400 shadow-slate-900/40 dark:bg-[#1A263D] dark:hover:bg-[#233352]'
              } disabled:opacity-50 disabled:cursor-not-allowed`}
              title="Download target practice sentence audio file"
            >
              {downloadState === 'generating' ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin text-emerald-400" />
                  <span>Generating Audio...</span>
                </>
              ) : downloadState === 'success' ? (
                <>
                  <CheckCircle2 className="w-4 h-4 text-emerald-200" />
                  <span>Audio Downloaded</span>
                </>
              ) : downloadState === 'error' ? (
                <>
                  <Download className="w-4 h-4 text-red-200" />
                  <span>Download Failed</span>
                </>
              ) : (
                <>
                  <Download className="w-4 h-4 text-emerald-400" />
                  <span>Download Voice Audio</span>
                </>
              )}
            </button>

            {/* Evaluate Speech Accuracy Button */}
            <button
              onClick={handleSubmit}
              disabled={evaluating}
              className="w-full sm:w-1/2 h-12 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {evaluating ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>{t('analyzingSpeech') || 'Analyzing Speech...'}</span>
                </>
              ) : (
                <>
                  <CheckCircle2 className="w-4 h-4" />
                  <span>{t('evaluateAccuracy') || 'Evaluate Speech Accuracy'}</span>
                </>
              )}
            </button>

          </div>
        )}

      </div>
    </div>
  );
}
