from typing import Dict, Any

class TranslationService:
    def __init__(self):
        # High-frequency literacy dictionary for Indian regional languages
        self.dictionary = {
            "Hindi": {
                "Hello": "नमस्ते (Namaste)",
                "Welcome": "स्वागत है (Swagat hai)",
                "Alphabet": "वर्णमाला (Varnamala)",
                "Words": "शब्द (Shabd)",
                "Sentences": "वाक्य (Vaakya)",
                "Reading": "पठन (Pathan)",
                "Writing": "लेखन (Lekhan)",
                "Speaking": "भाषण (Bhashan)",
                "Good job!": "बहुत बढ़िया! (Bahut badiya!)"
            },
            "Tamil": {
                "Hello": "வணக்கம் (Vanakkam)",
                "Welcome": "நல்வரவு (Nalvaravu)",
                "Alphabet": "எழுத்துக்கள் (Ezhuthukkal)",
                "Words": "சொற்கள் (Sorkal)",
                "Sentences": "வாக்கியங்கள் (Vaakiyangal)",
                "Reading": "வாசிப்பு (Vaasippu)",
                "Writing": "எழுதுதல் (Ezhuthuthal)",
                "Speaking": "பேசுதல் (Paesuthal)",
                "Good job!": "நன்று! (Nandru!)"
            },
            "Telugu": {
                "Hello": "నమస్కారం (Namaskaram)",
                "Welcome": "స్వాగతం (Swagatham)",
                "Alphabet": "అక్షరమాల (Aksharamala)",
                "Words": "పదాలు (Padaalu)",
                "Sentences": "వాక్యాలు (Vaakyaalu)",
                "Reading": "చదవడం (Chadavadam)",
                "Writing": "రాయడం (Raayadam)",
                "Speaking": "మాట్లాడటం (Maatlaadatam)",
                "Good job!": "శబాష్! (Shabash!)"
            },
            "Kannada": {
                "Hello": "నమస్కార (Namaskara)",
                "Welcome": "స్వాగత (Swagata)",
                "Alphabet": "అక్షరమాలె (Aksharamale)",
                "Words": "పదగళు (Padagalu)",
                "Sentences": "వాక్యగళు (Vaakyagalu)",
                "Reading": "ఓదువుదు (Oduvudu)",
                "Writing": "బరెయువుదు (Bareyuvudu)",
                "Speaking": "మాతనాಡುవుదు (Maatanaaduvudu)",
                "Good job!": "ఉత్తమ! (Uttama!)"
            },
            "Bengali": {
                "Hello": "নমস্কার (Nomoshkar)",
                "Welcome": "স্বাগতম (Shagotom)",
                "Alphabet": "বর্ণমালা (Bornomala)",
                "Words": "শব্দ (Shobdo)",
                "Sentences": "বাক্য (Bokko)",
                "Reading": "পড়া (Pora)",
                "Writing": "লেখা (Lekha)",
                "Speaking": "কথা বলা (Kotha bola)",
                "Good job!": "খুব ভালো! (Khub bhalo!)"
            }
        }

    def translate_text(self, text: str, target_language: str) -> str:
        lang_dict = self.dictionary.get(target_language, {})
        return lang_dict.get(text, text)

translation_service = TranslationService()
