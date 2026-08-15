// tts.js - Robust cross-browser Text-to-Speech engine supporting all Indian and global languages

export const LANGUAGE_LOCALE_MAP = {
  English: ['en-US', 'en-IN', 'en-GB', 'en'],
  Hindi: ['hi-IN', 'hi', 'hi_IN'],
  Tamil: ['ta-IN', 'ta', 'ta_IN', 'ta-LK'],
  Telugu: ['te-IN', 'te', 'te_IN'],
  Kannada: ['kn-IN', 'kn', 'kn_IN'],
  Malayalam: ['ml-IN', 'ml', 'ml_IN'],
  Marathi: ['mr-IN', 'mr', 'mr_IN'],
  Gujarati: ['gu-IN', 'gu', 'gu_IN'],
  Bengali: ['bn-IN', 'bn-BD', 'bn', 'bn_IN'],
  Punjabi: ['pa-IN', 'pa', 'pa_IN', 'pa-PK']
};

export const LANGUAGE_DEFAULT_LOCALE = {
  English: 'en-US',
  Hindi: 'hi-IN',
  Tamil: 'ta-IN',
  Telugu: 'te-IN',
  Kannada: 'kn-IN',
  Malayalam: 'ml-IN',
  Marathi: 'mr-IN',
  Gujarati: 'gu-IN',
  Bengali: 'bn-IN',
  Punjabi: 'pa-IN'
};

// Cache voices once retrieved
let cachedVoices = [];

function loadVoices() {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    cachedVoices = window.speechSynthesis.getVoices() || [];
  }
}

if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
  loadVoices();
  window.speechSynthesis.onvoiceschanged = () => {
    loadVoices();
  };
}

/**
 * Finds the best matching voice for a given language
 * @param {string} language - e.g. "Tamil", "Hindi", "English", "Telugu", etc.
 * @returns {SpeechSynthesisVoice|null}
 */
export function getBestVoice(language = 'English') {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
    return null;
  }

  const voices = cachedVoices.length > 0 ? cachedVoices : window.speechSynthesis.getVoices();
  if (!voices || voices.length === 0) return null;

  const targetLocales = LANGUAGE_LOCALE_MAP[language] || ['en-US', 'en'];
  const langLower = language.toLowerCase();

  // 1. Check exact language code match
  for (const loc of targetLocales) {
    const match = voices.find(v => v.lang && v.lang.toLowerCase() === loc.toLowerCase());
    if (match) return match;
  }

  // 2. Check prefix match (e.g. "ta", "hi", "te", "kn", "ml", "mr", "gu", "bn", "pa")
  const prefix = targetLocales[0].split('-')[0].toLowerCase();
  const prefixMatch = voices.find(v => v.lang && v.lang.toLowerCase().startsWith(prefix));
  if (prefixMatch) return prefixMatch;

  // 3. Check voice name contains language name (e.g. "Google हिन्दी", "Microsoft Valluvar - Tamil")
  const nameMatch = voices.find(v => v.name && v.name.toLowerCase().includes(langLower));
  if (nameMatch) return nameMatch;

  // 4. Fallback to any Indian English or default voice
  const inEnglish = voices.find(v => v.lang && v.lang.toLowerCase() === 'en-in');
  if (inEnglish) return inEnglish;

  const defaultVoice = voices.find(v => v.default) || voices[0];
  return defaultVoice || null;
}

/**
 * Plays text aloud using the best available voice and locale
 * @param {string} text - Text to speak
 * @param {string} language - Language name (e.g. "Tamil", "Hindi", "English", "Telugu", etc.)
 * @param {object} options - Optional rate, pitch, onEnd callback
 */
export function speakText(text, language = 'English', options = {}) {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
    console.warn("Speech Synthesis is not supported in this environment.");
    return false;
  }

  if (!text || typeof text !== 'string') return false;

  // Clean text from emojis and icons
  const cleanText = text
    .replace(/[\u{1F600}-\u{1F64F}\u{1F300}-\u{1F5FF}\u{1F680}-\u{1F6FF}\u{1F700}-\u{1F77F}\u{1F780}-\u{1F7FF}\u{1F800}-\u{1F8FF}\u{1F900}-\u{1F9FF}\u{1FA00}-\u{1FA6F}\u{1FA70}-\u{1FAFF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}]/gu, '')
    .replace(/["“”]/g, '')
    .trim();

  if (!cleanText) return false;

  try {
    window.speechSynthesis.cancel(); // Cancel any prior pending speech

    const utterance = new SpeechSynthesisUtterance(cleanText);
    const targetLocale = LANGUAGE_DEFAULT_LOCALE[language] || 'en-US';
    utterance.lang = targetLocale;
    utterance.rate = options.rate || 0.9; // Slightly gentle pace for learners
    utterance.pitch = options.pitch || 1.0;

    const matchedVoice = getBestVoice(language);
    if (matchedVoice) {
      utterance.voice = matchedVoice;
    }

    if (options.onEnd) {
      utterance.onend = options.onEnd;
    }
    if (options.onError) {
      utterance.onerror = options.onError;
    }

    window.speechSynthesis.speak(utterance);
    return true;
  } catch (err) {
    console.error("Error executing speech synthesis:", err);
    return false;
  }
}
