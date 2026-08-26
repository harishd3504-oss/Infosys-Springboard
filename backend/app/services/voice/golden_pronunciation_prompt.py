"""
Golden Prompt Engine for Human Pronunciation Analysis across all 10 supported languages:
English, Tamil (தமிழ்), Hindi (हिंदी), Telugu (తెలుగు), Kannada (ಕನ್ನಡ), 
Malayalam (മലയാളം), Marathi (मराठी), Gujarati (ગુજરાતી), Bengali (বাংলা), Punjabi (ਪੰਜਾਬੀ).
"""
import json
from typing import Dict, Any, Optional, List

# Language metadata and phonemic guidelines
SUPPORTED_LANGUAGES_META = {
    "English": {
        "native_name": "English",
        "code": "en-IN",
        "script": "Latin",
        "key_phonemes": "/θ/, /ð/, /v/, /w/, /ʃ/, /tʃ/, /dʒ/, /æ/, /ʌ/, /iː/, /ɪ/, /uː/, /ʊ/",
        "accent_tolerance_notes": "Accept Indian English rhotic/non-rhotic patterns, /v/-/w/ soft merge if intelligible, unaspirated plosives /p, t, k/."
    },
    "Tamil": {
        "native_name": "தமிழ்",
        "code": "ta-IN",
        "script": "Tamil",
        "key_phonemes": "Uyir (அ-ஔ), Mei (க்-ன்), Special: ழ (/ɻ/), ள (/ɭ/), ற (/r/), ண (/ɳ/), ன (/n/)",
        "accent_tolerance_notes": "Evaluate correct retroflex ழ (zh) and ள (L), plosive voicing rules in intervocalic contexts."
    },
    "Hindi": {
        "native_name": "हिंदी",
        "code": "hi-IN",
        "script": "Devanagari",
        "key_phonemes": "Swar (अ-औ), Vyanjan (क-ह), Aspirates (ख, घ, छ, झ, थ, ध, फ, भ), Retroflex (ट-ण) vs Dental (त-न)",
        "accent_tolerance_notes": "Check aspiration clarity on mahaprana consonants and retroflex vs dental tongue placement."
    },
    "Telugu": {
        "native_name": "తెలుగు",
        "code": "te-IN",
        "script": "Telugu",
        "key_phonemes": "Achulu (అ-ఔ), Hallulu (క-హ), Mahaprana (ఖ, ఘ, ఛ, ఝ, థ, ధ, ఫ, భ), Retroflex (ట-ణ)",
        "accent_tolerance_notes": "Aspiration on aspirated plosives and word-ending vowel purity (vowel harmony)."
    },
    "Kannada": {
        "native_name": "ಕನ್ನಡ",
        "code": "kn-IN",
        "script": "Kannada",
        "key_phonemes": "Swaragalu (ಅ-ಔ), Vyanjanagalu (ಕ-ಹ), Retroflex ಳ (/ɭ/), Mahaprana consonants",
        "accent_tolerance_notes": "Evaluate vowel length distinction (hrasva vs deergha) and retroflex ಳ."
    },
    "Malayalam": {
        "native_name": "മലയാളം",
        "code": "ml-IN",
        "script": "Malayalam",
        "key_phonemes": "Svarangal (അ-ഔ), Vyanjanangal (ക-ഹ), Chillaksharangal (ൽ, ൾ, ൺ, ൻ, ർ), ഴ (/ɻ/), റ (/r/)",
        "accent_tolerance_notes": "Evaluate pure Chillaksharam endings, distinct ഴ (zha) and റ (rra)."
    },
    "Marathi": {
        "native_name": "मराठी",
        "code": "mr-IN",
        "script": "Devanagari",
        "key_phonemes": "Swar, Vyanjan, Retroflex ळ (/ɭ/), Dental vs Palatal affricates (च, छ, ज, झ)",
        "accent_tolerance_notes": "Evaluate retroflex ळ and distinct pronunciations of च/ज before back vs front vowels."
    },
    "Gujarati": {
        "native_name": "ગુજરાતી",
        "code": "gu-IN",
        "script": "Gujarati",
        "key_phonemes": "Svar (અ-ઔ), Vyanjan (ક-હ), Retroflex ળ (/ɭ/), Murdhyan sounds",
        "accent_tolerance_notes": "Murmured/breathy voice vowels and retroflex ળ pronunciation."
    },
    "Bengali": {
        "native_name": "বাংলা",
        "code": "bn-IN",
        "script": "Bengali",
        "key_phonemes": "Shoroborno (অ-ঔ), Byanjonborno (ক-হ), Sh-sounds (শ, ষ, স), Chandrabindu nasal (ঁ)",
        "accent_tolerance_notes": "Evaluate initial inherent vowel rounding (/ɔ/ vs /o/) and correct sibilant quality (/ʃ/)."
    },
    "Punjabi": {
        "native_name": "ਪੰਜਾਬੀ",
        "code": "pa-IN",
        "script": "Gurmukhi",
        "key_phonemes": "Gurmukhi Akhri (ੳ-ਲ਼), Tonal consonants (ਘ, ਝ, ਢ, ਧ, ਭ), Bindi (ਂ), Tippi (ੰ)",
        "accent_tolerance_notes": "Evaluate tone pitch contours (high, mid, low) associated with historical voiced aspirates."
    }
}


def build_golden_pronunciation_prompt(
    target_text: str,
    transcript: str,
    audio_features: Dict[str, Any],
    language: str = "English",
    user_level: str = "Beginner",
    expected_pronunciation: Optional[str] = None,
    ai_service: str = "openai"
) -> str:
    """
    Builds the standardized Human Pronunciation Analysis Golden Prompt.
    Accepts dynamic AI service/provider (Groq, Gemini, OpenAI, Mock) without hardcoding.
    """
    lang_meta = SUPPORTED_LANGUAGES_META.get(language, SUPPORTED_LANGUAGES_META["English"])

    system_instructions = (
        "GOLDEN PROMPT — HUMAN PRONUNCIATION ANALYSIS\n\n"
        "You are an advanced multilingual pronunciation assessment engine.\n"
        "Your task is to evaluate the user's ACTUAL SPOKEN AUDIO, not merely the text returned by speech-to-text (STT).\n\n"
        "CRITICAL CORE RULE:\n"
        "NEVER mark pronunciation as wrong only because the speech-to-text transcript contains a spelling difference.\n"
        "The system must determine whether the learner actually pronounced the target correctly based primarily on the AUDIO/SPEECH SIGNAL.\n\n"
        "PRIORITY ORDER:\n"
        "1. ACTUAL AUDIO / SPEECH SIGNAL\n"
        "2. PHONETIC SOUND ANALYSIS\n"
        "3. STRESS AND SYLLABLE ANALYSIS\n"
        "4. TARGET WORD MATCH\n"
        "5. STT TRANSCRIPT (Supporting evidence only, NEVER the final authority)\n\n"
        "SCORING FORMULA:\n"
        "- phoneme_accuracy: 40%\n"
        "- vowel_accuracy: 15%\n"
        "- consonant_accuracy: 15%\n"
        "- stress_accuracy: 10%\n"
        "- syllable_accuracy: 10%\n"
        "- rhythm_intelligibility: 10%\n\n"
        "OUTPUT FORMAT REQUIREMENT:\n"
        "Return ONLY a strict valid JSON object matching the required schema. Do NOT include markdown code blocks, backticks, or text outside the JSON."
    )

    context_payload = {
        "TARGET_INFORMATION": {
            "target": target_text,
            "expected_pronunciation": expected_pronunciation or target_text,
            "language": language,
            "native_language_name": lang_meta["native_name"],
            "script": lang_meta["script"],
            "key_phonemes": lang_meta["key_phonemes"],
            "accent_tolerance_rules": lang_meta["accent_tolerance_notes"],
            "learner_level": user_level
        },
        "AUDIO_SIGNAL_METRICS": {
            "duration_seconds": audio_features.get("duration_seconds", 0.0),
            "rms_amplitude": audio_features.get("rms_amplitude", 0.0),
            "snr_db": audio_features.get("snr_db", 0.0),
            "audio_quality_score": audio_features.get("audio_quality", 0.8),
            "is_silent": audio_features.get("is_silent", False),
            "pitch_variability": audio_features.get("pitch_variability", 0.2),
            "spectral_flatness": audio_features.get("spectral_flatness", 0.35)
        },
        "SPEECH_TO_TEXT_SIGNAL": {
            "raw_transcript": transcript,
            "note": "STT spelling may vary due to ASR ambiguity, accents, or transcription differences. Prioritize audio sounds."
        },
        "REQUIRED_JSON_SCHEMA": {
            "target": "string",
            "transcript": "string",
            "voice_type": "human | likely_human | likely_synthetic | synthetic | unknown",
            "audio_quality": "good | moderate | poor | insufficient",
            "pronunciation": "correct | incorrect | partial | uncertain | insufficient_audio",
            "score": "integer (0-100)",
            "confidence": "float (0.0-1.0)",
            "phoneme_analysis": [
                {
                    "expected": "string",
                    "detected": "string",
                    "status": "correct | incorrect | partial",
                    "confidence": "float (0.0-1.0)"
                }
            ],
            "errors": [
                {
                    "type": "vowel_error | consonant_error | phoneme_substitution | phoneme_omission | phoneme_insertion | syllable_error | stress_error | rhythm_error | final_sound_error",
                    "expected": "string",
                    "detected": "string",
                    "severity": "minor | moderate | major"
                }
            ],
            "feedback": "string (Constructive, encouraging feedback explaining tongue position and acoustic adjustment)",
            "stt_warning": "string | null (Populate if STT differs from target but audio pronunciation is acceptable)"
        }
    }

    prompt = (
        f"{system_instructions}\n\n"
        f"--- CONTEXT DATA ---\n"
        f"{json.dumps(context_payload, ensure_ascii=False, indent=2)}\n\n"
        f"Generate the final JSON evaluation now."
    )

    return prompt
