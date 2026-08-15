import React, { useState } from 'react';
import { voiceService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import AudioRecorder from '../components/AudioRecorder';
import { Mic } from 'lucide-react';

export default function VoicePracticePage() {
  const [selectedTarget, setSelectedTarget] = useState("Namaste! Welcome to Sahaayak AI Literacy Platform.");
  const [result, setResult] = useState(null);

  const sampleTargets = [
    "Namaste! Welcome to Sahaayak AI Literacy Platform.",
    "Reading and writing open new opportunities for everybody.",
    "Practice speaking clearly every day to improve confidence.",
    "The sun rises in the east and sets in the west."
  ];

  const handleVoiceCompleted = async (targetText, base64Audio, liveTranscript) => {
    try {
      const res = await voiceService.evaluateVoice(null, targetText, base64Audio, liveTranscript);
      setResult(res.data);
    } catch (err) {
      console.error("Voice evaluation error:", err);
    }
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto py-6 space-y-8">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/60 text-emerald-700 dark:text-emerald-400 text-xs font-semibold">
            <Mic className="w-3.5 h-3.5" />
            <span>Powered by Sarvam AI Speech Engine</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
            Voice &amp; Pronunciation Lab
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Record your voice up to 30 seconds to receive instant phoneme accuracy and fluency feedback.
          </p>
        </div>

        {/* Target Selector Pills */}
        <div className="space-y-2">
          <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Select Practice Sentence:
          </label>
          <div className="space-y-2">
            {sampleTargets.map((target, idx) => (
              <button
                key={idx}
                onClick={() => { setSelectedTarget(target); setResult(null); }}
                className={`w-full text-left p-3.5 rounded-xl border text-sm transition-all ${
                  selectedTarget === target
                    ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-900 dark:text-emerald-300 font-semibold shadow-sm'
                    : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-[#151F32] hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300'
                }`}
              >
                "{target}"
              </button>
            ))}
          </div>
        </div>

        {/* Audio Recorder Component */}
        <AudioRecorder
          targetText={selectedTarget}
          onComplete={handleVoiceCompleted}
        />

        {/* Sarvam AI Feedback Display */}
        {result && (
          <div className="p-6 rounded-2xl bg-white dark:bg-[#151F32] border border-slate-200 dark:border-slate-800 shadow-sm space-y-6 text-center animate-in fade-in">
            <div className="space-y-1">
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">Sarvam AI Speech Analysis</h3>
              <p className="text-xs text-slate-500">Phoneme alignment &amp; pronunciation scoring result</p>
            </div>

            {/* Score Grid */}
            <div className="grid grid-cols-3 gap-3 max-w-md mx-auto">
              <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 text-center">
                <p className="text-[11px] text-slate-500">Pronunciation</p>
                <p className="text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{result.pronunciation_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 text-center">
                <p className="text-[11px] text-slate-500">Accuracy</p>
                <p className="text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{result.accuracy_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 text-center">
                <p className="text-[11px] text-slate-500">Fluency</p>
                <p className="text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{result.fluency_score}%</p>
              </div>
            </div>

            {/* Feedback note */}
            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-sm text-slate-800 dark:text-slate-200 font-medium">
              💡 {result.feedback}
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
