import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { voiceService } from '../services/api';
import { speakText } from '../utils/tts';
import AppLayout from '../layouts/AppLayout';
import AudioRecorder from '../components/AudioRecorder';
import { Mic, Volume2 } from 'lucide-react';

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

const MULTI_LANG_PRACTICE_TARGETS = {
  English: [
    "Namaste! Welcome to Sahaayak AI Literacy Platform.",
    "Reading and writing open new opportunities for everybody.",
    "Practice speaking clearly every day to improve confidence.",
    "The sun rises in the east and sets in the west."
  ],
  Hindi: [
    "नमस्ते! सहायक एआई साक्षरता मंच में आपका स्वागत है।",
    "पढ़ना और लिखना सभी के लिए नए अवसर खोलता है।",
    "आत्मविश्वास बढ़ाने के लिए रोज़ स्पष्ट बोलना सीखें।",
    "सूर्य पूर्व में उगता है और पश्चिम में अस्त होता है।"
  ],
  Tamil: [
    "வணக்கம்! சஹாயக் ஏஐ கற்றல் தளத்திற்கு நல்வரவு.",
    "வாசிப்பும் எழுத்தும் அனைவருக்கும் புதிய வாய்ப்புகளைத் தரும்.",
    "நம்பிக்கையை வளர்க்க தினமும் தெளிவாகப் பேசுங்கள்.",
    "சூரியன் கிழக்கில் உதித்து மேற்கில் மறைகிறது."
  ],
  Telugu: [
    "నమస్తే! సహాయక్ ఏఐ అభ్యాస వేదికకు స్వాగతం.",
    "చదవడం మరియు రాయడం అందరికీ కొత్త అవకాశాలను ఇస్తాయి.",
    "ఆత్మవిశ్వాసం పెంచుకోవడానికి ప్రతిరోజూ స్పష్టంగా మాట్లాడండి.",
    "సూర్యుడు తూర్పున ఉదయించి పడమరన అస్తమిస్తాడు."
  ],
  Kannada: [
    "ನಮಸ್ಕಾರ! ಸಹಾಯಕ AI ಸಾಕ್ಷರತೆ ವೇದಿಕೆಗೆ ಸ್ವಾಗತ.",
    "ಓದುವುದು ಮತ್ತು ಬರೆಯುವುದು ಎಲ್ಲರಿಗೂ ಹೊಸ ಅವಕಾಶಗಳನ್ನು ನೀಡುತ್ತದೆ.",
    "ಆತ್ಮವಿಶ್ವಾಸ ಹೆಚ್ಚಿಸಲು ಪ್ರತಿದಿನ ಸ್ಪಷ್ಟವಾಗಿ ಮಾತನಾಡಿ.",
    "ಸೂರ್ಯ ಪೂರ್ವದಲ್ಲಿ ಹುಟ್ಟಿ ಪಶ್ಚಿಮದಲ್ಲಿ ಮುಳುಗುತ್ತಾನೆ."
  ],
  Malayalam: [
    "നമസ്കാരം! സഹായക് AI സാക്ഷരതാ പ്ലാറ്റ്‌ഫോമിലേക്ക് സ്വാഗതം.",
    "വായനയും എഴുത്തും എല്ലാവർക്കും പുതിയ അവസരങ്ങൾ നൽകുന്നു.",
    "ആത്മവിശ്വാസം വർദ്ധിപ്പിക്കാൻ ദിവസവും വ്യക്തമായി സംസാരിക്കുക.",
    "സൂര്യൻ കിഴക്ക് ഉദിച്ച് പടിഞ്ഞാറ് അസ്തമിക്കുന്നു."
  ],
  Marathi: [
    "नमस्ते! सहायक एआय साक्षरता मंचावर आपले स्वागत आहे.",
    "वाचन आणि लेखन प्रत्येकासाठी नवीन संधी उपलब्ध करून देते.",
    "आत्मविश्वास वाढवण्यासाठी दररोज स्पष्टपणे बोला.",
    "सूर्य पूर्वेला उगवतो आणि पश्चिमेला मावळतो."
  ],
  Gujarati: [
    "નમસ્તે! સહાયક AI સાક્ષરતા મંચ પર તમારું સ્વાગત છે.",
    "વાંચન અને લેખન દરેક માટે નવી તકો ખોલે છે.",
    "આત્મવિશ્વાસ વધારવા માટે દરરોજ સ્પષ્ટ બોલવાની પ્રેક્ટિસ કરો.",
    "સૂર્ય પૂર્વમાં ઊગે છે અને પશ્ચિમમાં આથમે છે."
  ],
  Bengali: [
    "নমস্কার! সহায়ক এআই সাক্ষরতা প্ল্যাটফর্মে আপনাকে স্বাগতম।",
    "পড়া এবং লেখা সবার জন্য নতুন সুযোগ তৈরি করে।",
    "আত্মবিশ্বাস বাড়াতে প্রতিদিন স্পষ্টভাবে কথা বলার অভ্যাস করুন।",
    "সূর্য পূর্ব দিকে ওঠে এবং পশ্চিম দিকে অস্ত যায়।"
  ],
  Punjabi: [
    "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ! ਸਹਾਇਕ ਏਆਈ ਸਾਖਰਤਾ ਪਲੇਟਫਾਰਮ ਤੇ ਤੁਹਾਡਾ ਸਵਾਗਤ ਹੈ।",
    "ਪੜ੍ਹਨਾ ਅਤੇ ਲਿਖਣਾ ਹਰ ਕਿਸੇ ਲਈ ਨਵੇਂ ਮੌਕੇ ਖੋਲ੍ਹਦਾ ਹੈ।",
    "ਆਤਮ ਵਿਸ਼ਵਾਸ ਵਧਾਉਣ ਲਈ ਹਰ ਰੋਜ਼ ਸਪੱਸ਼ਟ ਬੋਲਣ ਦਾ ਅਭਿਆਸ ਕਰੋ।",
    "ਸੂਰਜ ਪੂਰਬ ਵਿੱਚ ਚੜ੍ਹਦਾ ਹੈ ਅਤੇ ਪੱਛਮ ਵਿੱਚ ਡੁੱਬਦਾ ਹੈ।"
  ]
};

export default function VoicePracticePage() {
  const { user } = useAuth();
  const { t, language } = useLanguage();
  const targetLang = user?.learning_language || language || 'English';
  
  const sampleTargets = MULTI_LANG_PRACTICE_TARGETS[targetLang] || MULTI_LANG_PRACTICE_TARGETS['English'];
  const [selectedTarget, setSelectedTarget] = useState(sampleTargets[0]);
  const [result, setResult] = useState(null);

  useEffect(() => {
    setSelectedTarget(sampleTargets[0]);
  }, [targetLang]);

  const speakSample = (text) => {
    speakText(text, targetLang);
  };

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
            <span>{t('targetLanguage')}: {targetLang} ({LANGUAGE_VOICE_MAP[targetLang] || 'en-US'})</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {t('voicePracticeTitle')} ({targetLang})
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            {t('voicePracticeSubtitle')}
          </p>
        </div>

        {/* Target Selector Pills */}
        <div className="space-y-2">
          <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider">
            {t('selectPracticeSentence')} ({targetLang}):
          </label>
          <div className="space-y-2">
            {sampleTargets.map((target, idx) => (
              <div
                key={idx}
                className={`p-3.5 rounded-xl border transition-all flex items-center justify-between gap-3 ${
                  selectedTarget === target
                    ? 'border-emerald-600 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-900 dark:text-emerald-300 font-semibold shadow-sm'
                    : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-[#151F32] hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300'
                }`}
              >
                <button
                  onClick={() => { setSelectedTarget(target); setResult(null); }}
                  className="flex-1 text-left text-sm"
                >
                  "{target}"
                </button>
                <button
                  onClick={() => speakSample(target)}
                  className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs flex items-center gap-1 shadow-sm shrink-0"
                  title={t('listenTarget')}
                >
                  <Volume2 className="w-3.5 h-3.5" /> {t('listenTarget')}
                </button>
              </div>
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
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">{t('sarvamAiAnalysis')}</h3>
              <p className="text-xs text-slate-500">{t('sarvamAiSubtitle')}</p>
            </div>

            {/* Score Grid */}
            <div className="grid grid-cols-3 gap-3 max-w-md mx-auto">
              <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 text-center">
                <p className="text-[11px] text-slate-500">{t('pronunciation')}</p>
                <p className="text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{result.pronunciation_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 text-center">
                <p className="text-[11px] text-slate-500">{t('accuracy')}</p>
                <p className="text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">{result.accuracy_score}%</p>
              </div>
              <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 text-center">
                <p className="text-[11px] text-slate-500">{t('fluency')}</p>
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
