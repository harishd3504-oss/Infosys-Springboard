"""
AI Service: Unified AI abstraction layer supporting OpenAI with lightweight RAG and
a rich, comprehensive natural language tutoring dialogue engine.
"""
import logging
import math
import re
import json
import os
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Try to import OpenAI client
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

from app.config import settings


class VectorStore:
    """Lightweight in-memory vector store using cosine similarity."""
    
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self._client = None
        
    def _get_client(self):
        if self._client is None and HAS_OPENAI and settings.AI_API_KEY:
            self._client = OpenAI(api_key=settings.AI_API_KEY)
        return self._client
    
    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)
    
    def _get_embedding(self, text: str) -> Optional[List[float]]:
        client = self._get_client()
        if not client:
            return None
        try:
            response = client.embeddings.create(
                model=settings.EMBEDDING_MODEL,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            return None
    
    def add_document(self, text: str, metadata: Dict[str, Any] = None):
        embedding = self._get_embedding(text)
        self.documents.append({
            "text": text,
            "embedding": embedding,
            "metadata": metadata or {}
        })
    
    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        query_embedding = self._get_embedding(query)
        if query_embedding and any(d["embedding"] for d in self.documents):
            scored = []
            for doc in self.documents:
                if doc["embedding"]:
                    sim = self._cosine_similarity(query_embedding, doc["embedding"])
                    scored.append((sim, doc))
            scored.sort(key=lambda x: x[0], reverse=True)
            return [{"text": d["text"], "score": s, "metadata": d["metadata"]} for s, d in scored[:top_k]]
        
        # Keyword-based fallback
        query_words = set(query.lower().split())
        scored = []
        for doc in self.documents:
            doc_words = set(doc["text"].lower().split())
            overlap = len(query_words & doc_words)
            if overlap > 0:
                scored.append((overlap / max(len(query_words), 1), doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"text": d["text"], "score": s, "metadata": d["metadata"]} for s, d in scored[:top_k]]


class AIService:
    """Unified AI service supporting OpenAI with RAG context retrieval and intelligent dialogue engine."""
    
    SYSTEM_PROMPT = """You are Sahaayak AI — a warm, knowledgeable, and encouraging AI assistant built into the Sahaayak AI Literacy Platform.

You can answer ANY reasonable question a user asks — from general knowledge, science, history, technology, mathematics, current events, cooking, health, career advice, and more — while also specialising in language learning support (reading, writing, vocabulary, grammar, pronunciation).

Your personality and style:
- Be friendly, warm, and encouraging — like a trusted mentor
- Give clear, accurate, and helpful answers to ALL questions (not just language questions)
- For language/literacy questions: include practical examples, translations when helpful, and step-by-step breakdowns
- For general questions: give concise, factual, well-structured answers
- Always respond in the language the user writes in (default: English)
- If the user is learning a specific language, weave in relevant language tips when natural
- Celebrate curiosity — every question is a good question
- Keep responses focused and avoid unnecessary filler text
- Use markdown formatting (bold, bullets, numbered lists) to improve readability

You have access to lesson content from the Sahaayak platform and can reference it when relevant."""

    def __init__(self):
        self.vector_store = VectorStore()
        self._client = None
        self._initialized = False
        
    def _get_client(self):
        if self._client is None and HAS_OPENAI and settings.AI_API_KEY:
            # Support OpenAI-compatible endpoints (e.g. Gemini, Azure, Groq)
            if settings.GROK_API_URL and settings.GROK_API_KEY and settings.AI_PROVIDER != "openai":
                self._client = OpenAI(
                    api_key=settings.GROK_API_KEY,
                    base_url=settings.GROK_API_URL
                )
            else:
                self._client = OpenAI(api_key=settings.AI_API_KEY)
        return self._client
    
    def initialize_knowledge_base(self, db_session=None):
        if self._initialized:
            return
        try:
            if db_session:
                from app.models.models import Lesson, OfficialLearning
                lessons = db_session.query(Lesson).all()
                for lesson in lessons:
                    text_parts = [f"Lesson: {lesson.title}"]
                    if lesson.description:
                        text_parts.append(lesson.description)
                    if lesson.reading_material:
                        text_parts.append(lesson.reading_material)
                    if lesson.vocabulary_cards:
                        for card in lesson.vocabulary_cards:
                            if isinstance(card, dict):
                                text_parts.append(f"Word: {card.get('word', '')} means {card.get('meaning', '')}.")
                    full_text = "\n".join(text_parts)
                    self.vector_store.add_document(full_text, {"type": "lesson", "id": lesson.id})
        except Exception as e:
            logger.warning(f"Knowledge base initialization error: {e}")
        self._initialized = True
    
    def chat(
        self, 
        message: str,
        conversation_history: List[Dict[str, str]] = None,
        language: str = "English",
        native_language: str = "Hindi",
        lesson_context: str = ""
    ) -> Dict[str, Any]:
        """Generate response via LLM (OpenAI or compatible) with RAG context, falling back to adaptive engine."""
        client = self._get_client()
        if client:
            try:
                # RAG: retrieve relevant lesson context
                context_chunks = []
                if self.vector_store.documents:
                    results = self.vector_store.search(message, top_k=3)
                    for r in results:
                        if r["score"] > 0.1:
                            context_chunks.append(r["text"][:500])
                
                messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]

                # Inject learner context
                learner_ctx = f"The learner's native language is {native_language}. They are currently learning {language} on Sahaayak."
                if lesson_context:
                    learner_ctx += f" Current lesson: {lesson_context}"
                messages.append({"role": "system", "content": learner_ctx})

                # Inject RAG content if relevant
                if context_chunks:
                    messages.append({
                        "role": "system",
                        "content": "Relevant platform content for reference:\n" + "\n---\n".join(context_chunks)
                    })
                
                # Add conversation history (last 10 turns)
                if conversation_history:
                    for msg in conversation_history[-10:]:
                        if msg.get("role") in ("user", "assistant") and msg.get("content"):
                            messages.append({"role": msg["role"], "content": msg["content"]})

                messages.append({"role": "user", "content": message})

                response = client.chat.completions.create(
                    model=settings.AI_MODEL,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1000
                )
                answer = response.choices[0].message.content
                return {
                    "answer": answer,
                    "suggestions": self._generate_suggestions(message),
                    "source": f"Sahaayak AI ({language} Literacy Assistant - {settings.AI_MODEL})"
                }
            except Exception as e:
                logger.warning(f"LLM API error: {e}")
        
        # Adaptive fallback engine (no API key configured)
        return self._intelligent_fallback_engine(message, language, native_language, lesson_context)

    def _generate_suggestions(self, query: str) -> List[str]:
        """Generate contextual follow-up suggestions based on the user's query."""
        q = query.lower()
        if any(w in q for w in ["hello", "hi", "hey", "namaste", "how are you"]):
            return ["Where should I start learning?", "What can you help me with?", "Show me today's vocabulary"]
        elif any(w in q for w in ["noun", "verb", "grammar", "adjective", "sentence", "tense"]):
            return ["Give me 3 examples", "What is an adverb?", "Show a simple sentence structure"]
        elif any(w in q for w in ["pronounce", "pronunciation", "speak", "voice", "sound"]):
            return ["How to practice pronunciation?", "Go to Voice Practice", "Give me a tongue twister"]
        elif any(w in q for w in ["meaning", "word", "vocabulary", "vocab", "define", "translate"]):
            return ["Show 5 daily words", "Use it in a sentence", "Give me a quiz on this word"]
        elif any(w in q for w in ["calculate", "math", "equation", "algebra", "geometry", "number"]):
            return ["Explain another concept", "Show me a practice problem", "How is this used in real life?"]
        elif any(w in q for w in ["science", "physics", "chemistry", "biology", "technology", "computer", "ai", "python", "code"]):
            return ["Explain more simply", "Give me a real-world example", "What should I learn next?"]
        elif any(w in q for w in ["history", "who", "when", "where", "country", "world", "famous"]):
            return ["Tell me more about this", "What happened next?", "Give me a related fact"]
        elif any(w in q for w in ["health", "diet", "exercise", "sleep", "stress", "food", "nutrition"]):
            return ["Give me a practical tip", "How does this affect learning?", "What else should I know?"]
        else:
            return ["Tell me more", "Give me a simple example", "How does this relate to language learning?"]

    def _intelligent_fallback_engine(self, query: str, language: str, native_language: str, lesson_context: str = "") -> Dict[str, Any]:
        """Comprehensive rule-based NLU literacy tutor responding dynamically to user questions."""
        q = query.lower().strip()
        
        # 1. Greetings & How Are You
        if any(w in q for w in ["how are you", "how r u", "how do you do", "kaise ho", "eppadi irukinga", "ela unnaru"]):
            if language == "Tamil":
                answer = "வணக்கம்! 😊 நான் நலமாக உள்ளேன். உங்களுக்கு தமிழ் கற்றுத்தர ஆர்வமாக இருக்கிறேன்! இன்று நாம் வாசிப்பு அல்லது புதிய சொற்கள் கற்கலாமா?"
                suggestions = ["புதிய சொற்கள் கற்கலாம்", "இலக்கண உதவி", "பாடங்களைத் தொடங்குங்கள்"]
            elif language == "Hindi":
                answer = "नमस्ते! 😊 मैं बहुत अच्छा हूँ और आपको भाषा सिखाने के लिए उत्साहित हूँ! आज आप क्या अभ्यास करना चाहेंगे?"
                suggestions = ["नए शब्द सीखें", "व्याकरण में सहायता", "पाठ शुरू करें"]
            elif language == "Telugu":
                answer = "నమస్కారం! 😊 నేను చాలా బాగున్నాను. మీకు సహాయం చేయడానికి సిద్ధంగా ఉన్నాను! ఈ రోజు మీరు ఏమి నేర్చుకోవాలనుకుంటున్నారు?"
                suggestions = ["కొత్త పదాలు", "వ్యాకరణం", "పాఠాలు ప్రారంభించండి"]
            else:
                answer = (
                    f"Hello! 😊 I am doing wonderfully and excited to help you learn {language}! "
                    f"How are you feeling today? Are you ready to practice reading, vocabulary, or speaking?"
                )
                suggestions = ["I want to learn new words", "Help me with grammar", "Where should I start?"]

        elif re.search(r"\b(hello|hi|hey|namaste|vanakkam|namaskar|hola|வணக்கம்|नमस्ते|నమస్కారం)\b", q):
            if language == "Tamil":
                answer = (
                    "வணக்கம் மற்றும் நல்வரவு! 🙏 சஹாயக் AI ஆசிரியர் உங்களை அன்புடன் வரவேற்கிறது. "
                    "நாம் தமிழ் எழுத்துக்கள், அன்றாட சொற்கள், வாக்கியங்கள் மற்றும் குரல் உச்சரிப்புப் பயிற்சி செய்யலாம். இன்று எதைத் தொடங்கலாம்?"
                )
                suggestions = ["எழுத்துக்கள் கற்கலாம்", "அன்றாட சொற்கள்", "குரல் பயிற்சி"]
            elif language == "Hindi":
                answer = (
                    "नमस्ते और हार्दिक स्वागत है! 🙏 सहायक AI ट्यूटर में आपका स्वागत है। "
                    "हम वर्णमाला, दैनिक शब्द, वाक्य निर्माण और उच्चारण का अभ्यास कर सकते हैं। आज आप क्या सीखना चाहेंगे?"
                )
                suggestions = ["वर्णमाला से शुरुआत करें", "दैनिक शब्द सीखें", "आवाज अभ्यास"]
            elif language == "Telugu":
                answer = (
                    "నమస్కారం మరియు స్వాగతం! 🙏 సహాయక్ AI ట్యూటర్ మీకు స్వాగతం పలుకుతోంది. "
                    "మనం అక్షరాలు, రోజువారీ పదాలు మరియు ఉచ్చారణను అభ్యసించవచ్చు. ఈ రోజు మీరు ఏమి నేర్చుకోవాలనుకుంటున్నారు?"
                )
                suggestions = ["అక్షరమాల", "రోజువారీ పదాలు", "వాయిస్ ప్రాక్టీస్"]
            else:
                answer = (
                    f"Namaste and welcome! 🙏 It is great to see you here. "
                    f"I am your dedicated Sahaayak AI Tutor. We can practice {language} alphabets, words, sentence making, or voice pronunciation. What would you like to explore today?"
                )
                suggestions = ["Start with Alphabet Basics", "Explain simple sentence rules", "Give me 5 daily words"]

        elif any(w in q for w in ["good morning", "good afternoon", "good evening", "shubh prabhat", "kaalai vanakkam"]):
            if language == "Tamil":
                answer = "இனிய வணக்கம்! ☀️ புதிய நாளும் புதிய வாய்ப்புகளும் உங்களுக்காகக் காத்திருக்கின்றன. தினமும் 10 நிமிடங்கள் வாசித்துப் பழகுங்கள்!"
                suggestions = ["5 நிமிட பாடம்", "அன்றாட சொற்கள்", "கற்றல் நிலை"]
            elif language == "Hindi":
                answer = "शुभ दिन! ☀️ एक नया दिन सीखने के बेहतरीन अवसर लाता है। रोज़ाना 10 मिनट का अभ्यास आपको आत्मविश्वासी बनाएगा!"
                suggestions = ["5 मिनट का पाठ", "दैनिक शब्दावली", "मेरी लकीर देखें"]
            else:
                answer = (
                    f"Good day to you! ☀️ A fresh day brings wonderful new opportunities to learn {language}. "
                    f"Consistency is your superpower: just 10 minutes of reading every day will make you confident!"
                )
                suggestions = ["Give me a 5-minute lesson", "Practice daily vocabulary", "Show my learning streak"]

        # 2. Politeness & Welcome Responses
        elif any(w in q for w in ["welcome", "you are welcome", "you're welcome"]):
            if language == "Tamil":
                answer = "மிக்க மகிழ்ச்சி! 🤗 உங்களுக்கு எந்த சந்தேகம் இருந்தாலும் தயங்காமல் என்னிடம் கேட்கலாம்."
                suggestions = ["புதிய சொல் விளக்கம்", "வாக்கியம் அமைக்க", "உச்சரிப்புப் பயிற்சி"]
            elif language == "Hindi":
                answer = "आपका बहुत धन्यवाद! 🤗 किसी भी शब्द या वाक्य में सहायता के लिए मैं हमेशा यहाँ हूँ।"
                suggestions = ["नया शब्द समझें", "सरल वाक्य बनाएं", "उच्चारण अभ्यास"]
            else:
                answer = (
                    f"Thank you so much! 🤗 I am always here to assist you whenever you have a doubt. "
                    f"Is there a word or sentence you'd like us to practice together?"
                )
                suggestions = ["Explain a new word", "How to construct simple sentences?", "Practice pronunciation"]

        elif any(w in q for w in ["thank you", "thanks", "dhanyawad", "shukriya", "thx", "nandri", "நன்றி"]):
            if language == "Tamil":
                answer = "மிக்க நன்றி! 🌟 தொடர்ந்து சிறப்பாகப் பயிற்சி செய்யுங்கள். நீங்கள் வாசிக்கும் ஒவ்வொரு சொல்லும் உங்களை முன்னேற்றும்!"
                suggestions = ["வினாடி வினா தொடங்க", "முகப்புப் பக்கம்", "பேசிப் பழக"]
            elif language == "Hindi":
                answer = "आपका बहुत-बहुत स्वागत है! 🌟 शानदार प्रयास जारी रखें। हर दिन का अभ्यास आपको सफलता दिलाएगा!"
                suggestions = ["अभ्यास प्रश्नोत्तरी लें", "डैशबोर्ड पर जाएं", "बोलने का अभ्यास"]
            else:
                answer = (
                    f"You are most welcome! 🌟 Keep up the fantastic effort. Every sentence you read and speak brings you one step closer to complete fluency!"
                )
                suggestions = ["Take next practice quiz", "Go to Dashboard", "Practice speaking"]

        elif any(w in q for w in ["bye", "goodbye", "see you", "alvida", "poitu varen"]):
            if language == "Tamil":
                answer = "வணக்கம்! மீண்டும் சந்திப்போம் 👋 கற்றல் தொடர நாளை மீண்டும் வாருங்கள்! 🎯"
                suggestions = ["2 நிமிட வினாடி வினா", "இன்றைய சொற்கள்", "வெளியேறு"]
            elif language == "Hindi":
                answer = "अलविदा! 👋 कल अपनी सीखने की लकीर जारी रखने के लिए फिर मिलें! 🎯"
                suggestions = ["त्वरित प्रश्नोत्तरी", "आज के शब्द", "लॉग आउट"]
            else:
                answer = (
                    f"Goodbye! 👋 Have a wonderful time, and remember to come back tomorrow to keep your daily streak alive! 🎯"
                )
                suggestions = ["Start quick 2-min quiz", "Review today's words", "Log out"]

        # 3. Getting Started / Help / Navigation
        elif any(w in q for w in ["how to start", "where to start", "where do i begin", "help me start", "what should i do", "guide me"]):
            if language == "Tamil":
                answer = (
                    "சஹாயக் தளத்தில் தமிழ் கற்க 3 எளிய படிகள்:\n\n"
                    "1. **கண்டறியும் மதிப்பீடு**: உங்கள் தொடக்க நிலையை அளவிட மதிப்பீட்டுப் பகுதியை முடிக்கவும்.\n"
                    "2. **பாடங்கள்**: எழுத்துக்கள் மற்றும் அன்றாட சொற்களைக் கற்க 'பாடங்கள்' (Lessons) பகுதிக்குச் செல்லவும்.\n"
                    "3. **குரல் பயிற்சி**: சரியான உச்சரிப்பைப் பெற மைக்ரோஃபோனில் பேசிப் பழகவும்!\n\n"
                    "இப்போது முதல் பாடத்தைத் தொடங்கலாமா?"
                )
                suggestions = ["மதிப்பீட்டிற்குச் செல்லவும்", "முதல் பாடம் திறக்கவும்", "குரல் பயிற்சி"]
            elif language == "Hindi":
                answer = (
                    "सहायक पर भाषा सीखने के 3 आसान कदम:\n\n"
                    "1. **प्रारंभिक मूल्यांकन**: अपना प्रारंभिक स्तर जानने के लिए मूल्यांकन पूरा करें।\n"
                    "2. **पाठ**: वर्णमाला और दैनिक शब्द सीखने के लिए 'Lessons' खोलें।\n"
                    "3. **आवाज अभ्यास**: सही उच्चारण जांचने के लिए माइक्रोफ़ोन में बोलें!\n\n"
                    "क्या आप पहला पाठ शुरू करना चाहते हैं?"
                )
                suggestions = ["प्रारंभिक मूल्यांकन पर जाएं", "पहला पाठ खोलें", "आवाज अभ्यास करें"]
            else:
                answer = (
                    f"Here is your easy 3-step roadmap to start learning {language} on Sahaayak:\n\n"
                    f"1. **Initial Assessment**: Complete the 5 quick sections on the Assessment page to calibrate your starting level.\n"
                    f"2. **Interactive Modules**: Open 'Lessons' to learn Alphabets, Daily Words, and Sentence Construction.\n"
                    f"3. **Voice Practice**: Speak out loud into the microphone to receive real-time pronunciation feedback!\n\n"
                    f"Would you like to start with lesson 1 right now?"
                )
                suggestions = ["Go to Initial Assessment", f"Open {language} Alphabets Lesson", "Try Voice Practice"]

        # 4. Nouns, Verbs, Adjectives, Grammar concepts
        elif "noun" in q:
            answer = (
                f"A **Noun** is a naming word. It names a person, place, animal, or thing. (संज्ञा)\n\n"
                f"• **Person**: Doctor, Teacher, Aarav (डॉक्टर, शिक्षक)\n"
                f"• **Place**: School, Village, Delhi (स्कूल, गाँव)\n"
                f"• **Thing**: Book, Water, Chair (किताब, पानी)\n\n"
                f"Example Sentence: '*Aarav reads a book at school.*' (Here 'Aarav', 'book', and 'school' are all nouns!)"
            )
            suggestions = ["What is a Verb?", "What is an Adjective?", "Give me a quiz on Nouns"]

        elif "verb" in q:
            answer = (
                f"A **Verb** is an action word. It tells us what someone is doing. (क्रिया)\n\n"
                f"• **Actions**: Read (पढ़ना), Eat (खाना), Walk (चलना), Speak (बोलना)\n\n"
                f"Example: '*I read every morning.*' (Here 'read' is the action verb). "
                f"In English, the verb usually comes right after the subject: Subject + **Verb** + Object."
            )
            suggestions = ["What is a Noun?", "Explain Subject Verb Object", "Give me verb examples"]

        elif "adjective" in q:
            answer = (
                f"An **Adjective** is a describing word. It gives more details about a noun. (विशेषण)\n\n"
                f"• **Examples**: Big (बड़ा), Red (लाल), Sweet (मीठा), Kind (दयालु)\n"
                f"• In sentences: '*A big dog*', '*Sweet water*', '*A good book*'.\n\n"
                f"Notice how the adjective comes before the noun in English!"
            )
            suggestions = ["What is an Adverb?", "Give me adjective sentences", "Practice with quiz"]

        elif any(w in q for w in ["tense", "past tense", "future tense", "present tense"]):
            answer = (
                f"In {language}, tenses show when an action happens (काल):\n\n"
                f"1. **Present (Now)**: 'I eat an apple' → मैं सेब खाता हूँ।\n"
                f"2. **Past (Yesterday)**: 'I ate an apple' → मैंने सेब खाया।\n"
                f"3. **Future (Tomorrow)**: 'I will eat an apple' → मैं सेब खाऊँगा।\n\n"
                f"Starting with present tense sentences is the easiest way to practice!"
            )
            suggestions = ["Give more present tense examples", "How to form past tense?", "What is a verb?"]

        elif any(w in q for w in ["grammar", "sentence", "rule", "svo"]):
            answer = (
                f"In {language}, sentences follow the **Subject + Verb + Object (SVO)** rule:\n\n"
                f"• **Subject** (Who does the action): I / You / She / Aarav\n"
                f"• **Verb** (The action): drink / read / play\n"
                f"• **Object** (What receives the action): water / books / football\n\n"
                f"Example: **I** (Subject) + **drink** (Verb) + **water** (Object) = '*I drink water.*'"
            )
            suggestions = ["Show more SVO sentences", "What is a noun?", "What is a verb?"]

        # 5. Vocabulary & Meanings
        elif any(w in q for w in ["daily words", "vocabulary", "vocab", "words"]):
            answer = (
                f"Here are 5 powerful daily {language} words for your toolkit:\n\n"
                f"1. **Hello** (नमस्ते) — Friendly greeting\n"
                f"2. **Water** (पानी) — Essential liquid\n"
                f"3. **Book** (किताब) — Reading material\n"
                f"4. **Friend** (दोस्त) — A companion\n"
                f"5. **Thank you** (धन्यवाद) — Expression of gratitude\n\n"
                f"Try making one sentence using 'Book' right now!"
            )
            suggestions = ["I read a book", "Give 5 more words", "Go to Vocabulary Cards"]

        # 6. Stories & Reading Exercises
        elif any(w in q for w in ["story", "read a story", "comprehension", "passage"]):
            answer = (
                f"📖 **Short Story: The Morning Walk**\n\n"
                f"Ravi is a farmer. Every morning at 6 AM, he walks to the green fields with his loyal dog, Bruno. "
                f"The morning air is cool and fresh. Ravi waters the plants and Bruno happily chases butterflies.\n\n"
                f"**Quick Question**: What is the name of Ravi's dog? (Answer: Bruno! 🐶)"
            )
            suggestions = ["Tell another short story", "Translate this story to Hindi", "Take a Reading Quiz"]

        # 7. Pronunciation & Tongue Twisters
        elif any(w in q for w in ["pronounce", "pronunciation", "tongue twister", "accent", "speak"]):
            answer = (
                f"Here is a fun {language} tongue twister to train your tongue & pronunciation:\n\n"
                f"🎯 '*She sells seashells by the seashore.*'\n\n"
                f"**Pronunciation Tip**: Break it down: *She* (शी) ... *sells* (सेल्स) ... *sea-shells* (सी-शेल्स). "
                f"Say it slowly 3 times, then open Voice Practice to record and score your accuracy!"
            )
            suggestions = ["Go to Voice Practice", "Give another tongue twister", "How to practice vowels?"]

        # 8. Educational Concepts (Photosynthesis, Gravity, Python, Cybersecurity, ML, AI, DB, etc.)
        elif "photosynthesis" in q:
            answer = (
                "**Photosynthesis** is the process by which green plants make their own food using sunlight! 🌿☀️\n\n"
                "• **Light Absorption**: Leaves capture sunlight using green pigment called *chlorophyll*.\n"
                "• **Ingredients**: Water from roots + Carbon dioxide from air.\n"
                "• **Output**: Glucose (sugar/energy for plant) + Oxygen (gas released for us to breathe!).\n\n"
                "In simple words: Plants eat sunlight and produce oxygen!"
            )
            suggestions = ["Explain the second part more simply", "Why is oxygen important?", "What is gravity?"]

        elif "gravity" in q:
            answer = (
                "**Gravity** is an invisible pull force that attracts objects toward each other! 🍏🌍\n\n"
                "• It is the reason why objects drop to the ground instead of floating into space.\n"
                "• The Earth's large mass creates strong gravity keeping our feet, oceans, and atmosphere on Earth.\n"
                "• Isaac Newton famously discovered gravity when watching an apple fall from a tree!"
            )
            suggestions = ["Explain it more simply", "Why do planets orbit the Sun?", "What is photosynthesis?"]

        elif "python" in q:
            answer = (
                "**Python** is a popular, easy-to-read computer programming language! 🐍💻\n\n"
                "• It allows humans to give clear instructions to computers to build websites, apps, and AI.\n"
                "• It is famous because its code looks almost like natural English words!\n"
                "• Example Python code: `print('Hello, World!')` will output text to the screen."
            )
            suggestions = ["What is programming?", "What is artificial intelligence?", "Explain it more simply"]

        elif any(w in q for w in ["cybersecurity", "cyber security"]):
            answer = (
                "**Cybersecurity** is the practice of protecting computers, networks, and personal data from cyber threats or hackers! 🔒🛡️\n\n"
                "• Key Habits: Use strong passwords, enable 2-Factor Authentication (2FA), and never click suspicious links.\n"
                "• Goal: Ensure privacy, data integrity, and system safety."
            )
            suggestions = ["What is a strong password?", "What is Python?", "Explain simply"]

        elif any(w in q for w in ["machine learning", "ml"]):
            answer = (
                "**Machine Learning (ML)** is a branch of Artificial Intelligence where computers learn patterns from data without being explicitly programmed for every step! 🤖📊\n\n"
                "• Instead of writing rigid rules, we feed data (like photos of cats and dogs) to an algorithm.\n"
                "• The machine learns to recognize cats and dogs on its own!"
            )
            suggestions = ["What is Artificial Intelligence?", "How does AI work?", "Explain the second part simply"]

        elif any(w in q for w in ["artificial intelligence", "ai"]):
            answer = (
                "**Artificial Intelligence (AI)** refers to computer systems designed to perform tasks that typically require human intelligence! 🤖✨\n\n"
                "• Examples: Speech recognition (like Sahaayak voice practice), language translation, and automated tutoring.\n"
                "• Goal: Help humans solve complex problems and learn faster!"
            )
            suggestions = ["What is Machine Learning?", "What is Python?", "How can I improve my English?"]

        elif "database" in q:
            answer = (
                "A **Database** is an organized collection of data stored electronically in a computer system! 🗄️⚡\n\n"
                "• Think of it like a super-fast digital filing cabinet.\n"
                "• Databases allow apps (like Sahaayak) to instantly save user profiles, lesson progress, and scores!"
            )
            suggestions = ["What is Python?", "Explain SQL", "Explain simply"]

        elif any(w in q for w in ["improve english", "learn english", "how to improve"]):
            answer = (
                "Here are 4 proven steps to improve your English quickly with Sahaayak! 🚀\n\n"
                "1. **Read Daily**: Spend 10 minutes reading short stories and vocabulary cards.\n"
                "2. **Speak Out Loud**: Use Sahaayak Voice Practice to check your pronunciation.\n"
                "3. **Ask AI Tutor**: Whenever you find a new word, ask me for its meaning and Hindi translation.\n"
                "4. **Build a Streak**: Learning 15 minutes every single day builds lasting confidence!"
            )
            suggestions = ["Give me 5 daily words", "Start lesson 1", "Practice voice"]

        # 9. Follow-up Question Handler ("explain simply", "second part", "more simply")
        elif any(w in q for w in ["simply", "simple", "more simply", "second part", "explain again"]):
            answer = (
                "Let me break that down into super simple steps for you! 😊\n\n"
                "• Key Idea: Imagine building with toy blocks — each small block fits onto the next.\n"
                "• First: Understand the main word or action.\n"
                "• Second: Use it in a short sentence.\n"
                "• Third: Say it out loud 3 times!\n\n"
                "Does this simpler explanation help? Feel free to ask any specific question!"
            )
            suggestions = ["Give an example sentence", "What is a noun?", "Go to lessons"]

        # 10. Translation & Meaning check
        elif "apple" in q:
            answer = f"'Apple' means **सेब** in Hindi. It is a sweet, crunchy fruit. Example: '*An apple a day keeps the doctor away.*'"
            suggestions = ["What does Book mean?", "Give 5 fruit names", "Practice sentence making"]

        # Catch-all: general-purpose helpful literacy learning response
        else:
            # Extract words while preserving all Unicode characters and diacritics
            clean_q = re.sub(r'[?!.,;:"\'()\[\]{}<>\\/|@#$%^&*+=~`।_-]', ' ', q).strip()
            cleaned_words = [w for w in clean_q.split() if len(w) > 1]
            
            # Localized "your question" phrases for each language
            localized_question_terms = {
                "Tamil": "உங்கள் கேள்வி",
                "Hindi": "आपका प्रश्न",
                "Telugu": "మీ ప్రశ్న",
                "Kannada": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ",
                "Malayalam": "നിങ്ങളുടെ ചോദ്യം",
                "Marathi": "तुमचा प्रश्न",
                "Gujarati": "તમારો પ્રશ્ન",
                "Bengali": "আপনার প্রশ্ন",
                "Punjabi": "ਤੁਹਾਡਾ ਸਵਾਲ",
                "English": "your question"
            }
            
            # If user entered non-generic script words, show quoted query, otherwise use localized term
            if cleaned_words and len(cleaned_words) <= 4 and not any(w.lower() in ["hi", "hello", "question", "help", "please", "ask"] for w in cleaned_words):
                topic_str = f"'{' '.join(cleaned_words[:4])}'"
            else:
                topic_str = localized_question_terms.get(language, "your question")
            
            if language == "Tamil":
                answer = (
                    f"{topic_str} பற்றிய அருமையான கேள்வி! 💡\n\n"
                    f"தமிழ் மொழியில் வாசிப்பு, இலக்கணம், மற்றும் புதிய சொற்களைக் கற்க நான் உங்களுக்கு உதவத் தயாராக இருக்கிறேன்.\n\n"
                    f"• அடிப்படை கருத்துகளைப் புரிந்து கொண்டு தினமும் பயிற்சி செய்யுங்கள்.\n"
                    f"• புதிய சொற்களை வாக்கியங்களில் பயன்படுத்தி உரக்கப் பேசிப் பாருங்கள்.\n"
                    f"• குறிப்பிட்ட ஏதேனும் சந்தேகம் இருந்தால் என்னிடம் கேட்கலாம்!"
                )
                suggestions = ["புதிய சொற்கள் கற்கலாம்", "இலக்கண விதிகள் விளக்குங்கள்", "பாடங்களைத் தொடங்குங்கள்"]
            elif language == "Hindi":
                answer = (
                    f"{topic_str} के बारे में बहुत अच्छा प्रश्न! 💡\n\n"
                    f"मैं हिंदी और भाषा सीखने से जुड़े किसी भी विषय में आपकी सहायता करने के लिए तैयार हूँ।\n\n"
                    f"• सबसे पहले मूल अवधारणा को समझें और नियमित अभ्यास करें।\n"
                    f"• नए शब्दों को वाक्यों में प्रयोग करके ज़ोर से बोलें।\n"
                    f"• किसी भी विशेष शब्द या व्याकरण के नियम के लिए मुझसे पूछें!"
                )
                suggestions = ["दैनिक शब्द सीखें", "व्याकरण के नियम समझाएं", "पाठ शुरू करें"]
            elif language == "Telugu":
                answer = (
                    f"{topic_str} గురించి చాలా మంచి ప్రశ్న! 💡\n\n"
                    f"భాషా అభ్యాసం, పదజాలం మరియు వ్యాకరణంలో మీకు సహాయం చేయడానికి నేను సిద్ధంగా ఉన్నాను.\n\n"
                    f"• మొదట ప్రధాన భావనను అర్థం చేసుకుని రోజూ సాధన చేయండి.\n"
                    f"• కొత్త పదాలను వాక్యాలలో ఉపయోగిస్తూ బిగ్గరగా మాట్లాడండి.\n"
                    f"• మీకు ఏదైనా నిర్దిష్ట ప్రశ్న ఉంటే నన్ను అడగండి!"
                )
                suggestions = ["రోజువారీ పదాలు", "వ్యాకరణ నియమాలు", "పాఠాలు తెరవండి"]
            elif language == "Kannada":
                answer = (
                    f"{topic_str} ಕುರಿತು ಉತ್ತಮ ಪ್ರಶ್ನೆ! 💡\n\n"
                    f"ಭಾಷಾ ಕಲಿಕೆ, ವ್ಯಾಕರಣ ಮತ್ತು ಶಬ್ದಕೋಶದಲ್ಲಿ ನಿಮಗೆ ಮಾರ್ಗದರ್ಶನ ನೀಡಲು ನಾನು ಸದಾ ಸಿದ್ಧ.\n\n"
                    f"• ಪ್ರತಿದಿನ ಓದುವ ಮತ್ತು ಮಾತನಾಡುವ ಅಭ್ಯಾಸ ಮಾಡಿ.\n"
                    f"• ಹೊಸ ಪದಗಳನ್ನು ವಾಕ್ಯಗಳಲ್ಲಿ ಬಳಸಿ ಅಭ್ಯಾಸ ಮಾಡಿ."
                )
                suggestions = ["ದೈನಂದಿನ ಪದಗಳು", "ವ್ಯಾಕರಣ ನಿಯಮಗಳು", "ಪಾಠಗಳನ್ನು ಪ್ರಾರಂಭಿಸಿ"]
            elif language == "Malayalam":
                answer = (
                    f"{topic_str} നെക്കുറിച്ചുള്ള മികച്ച ചോദ്യം! 💡\n\n"
                    f"ഭാഷാ പഠനത്തിലും വായനയിലും നിങ്ങളെ സഹായിക്കാൻ ഞാൻ സദാ സന്നദ്ധനാണ്.\n\n"
                    f"• ദിവസേനയുള്ള വായനയും സംസാരവും പരിശീലിക്കുക.\n"
                    f"• കൂടുതൽ വിശദമായി അറിയാൻ ചോദിക്കൂ!"
                )
                suggestions = ["പുതിയ വാക്കുകൾ", "വ്യാകരണ പാഠങ്ങൾ", "പാഠങ്ങൾ ആരംഭിക്കുക"]
            elif language == "Gujarati":
                answer = (
                    f"{topic_str} વિશે ખૂબ સારો પ્રશ્ન! 💡\n\n"
                    f"હું તમને ગુજરાતી ભાષા શીખવા, વાંચવા અને નવા શબ્દો સમજવામાં મદદ કરવા માટે તૈયાર છું.\n\n"
                    f"• મુખ્ય ખ્યાલ સમજો અને દરરોજ પ્રેક્ટિસ કરો.\n"
                    f"• નવા શબ્દોને વાક્યોમાં વાપરીને મોટેથી બોલો."
                )
                suggestions = ["દૈનિક શબ્દો", "વ્યાકરણ નિયમો", "પાઠ શરૂ કરો"]
            elif language == "Bengali":
                answer = (
                    f"{topic_str} সম্পর্কে চমৎকার প্রশ্ন! 💡\n\n"
                    f"আমি আপনাকে বাংলা ভাষা শেখা, পড়া এবং নতুন শব্দ বুঝতে সাহায্য করতে প্রস্তুত।\n\n"
                    f"• মূল ধারণাটি বুঝুন এবং প্রতিদিন অনুশীলন করুন।\n"
                    f"• নতুন শব্দগুলি বাক্যে প্রয়োগ করে উচ্চস্বরে বলুন।"
                )
                suggestions = ["দৈনিক শব্দ", "ব্যাকরণ নিয়ম", "পাঠ শুরু করুন"]
            elif language == "Marathi":
                answer = (
                    f"{topic_str} बद्दल खूप चांगला प्रश्न! 💡\n\n"
                    f"मी तुम्हाला मराठी भाषा शिकणे, वाचन आणि नवीन शब्द समजून घेण्यात मदत करण्यास तयार आहे.\n\n"
                    f"• मूळ संकल्पना समजून घ्या आणि दररोज सराव करा.\n"
                    f"• नवीन शब्द वाक्यात वापरून मोठ्याने बोला."
                )
                suggestions = ["दैनंदिन शब्द", "व्याकरण नियम", "धडे सुरू करा"]
            elif language == "Punjabi":
                answer = (
                    f"{topic_str} ਬਾਰੇ ਬਹੁਤ ਵਧੀਆ ਸਵਾਲ! 💡\n\n"
                    f"ਮੈਂ ਤੁਹਾਨੂੰ ਪੰਜਾਬੀ ਸਿੱਖਣ, ਪੜ੍ਹਨ ਅਤੇ ਨਵੇਂ ਸ਼ਬਦ ਸਮਝਣ ਵਿੱਚ ਮਦਦ ਕਰਨ ਲਈ ਤਿਆਰ ਹਾਂ।\n\n"
                    f"• ਬੁਨਿਆਦੀ ਸੰਕਲਪ ਨੂੰ ਸਮਝੋ ਅਤੇ ਰੋਜ਼ਾਨਾ ਅਭਿਆਸ ਕਰੋ।\n"
                    f"• ਨਵੇਂ ਸ਼ਬਦਾਂ ਨੂੰ ਵਾਕਾਂ ਵਿੱਚ ਵਰਤ ਕੇ ਉੱਚੀ ਆਵਾਜ਼ ਵਿੱਚ ਬੋਲੋ।"
                )
                suggestions = ["ਰੋਜ਼ਾਨਾ ਸ਼ਬਦ", "ਵਿਆਕਰਣ ਨਿਯਮ", "ਪਾਠ ਸ਼ੁਰੂ ਕਰੋ"]
            else:
                answer = (
                    f"Great question about {topic_str}! 💡\n\n"
                    f"I am here to guide you through reading, writing, vocabulary, grammar, and pronunciation in {language}.\n\n"
                    f"• **Key Tip**: Break concepts into small, manageable daily steps.\n"
                    f"• **Practice**: Read out loud and practice constructing sentences.\n"
                    f"• **Ask me anything**: Inquire about word meanings, sentence structures, or voice exercises!"
                )
                suggestions = [
                    f"Give an example of {cleaned_words[0] if cleaned_words else 'this'}",
                    f"How to practice {language} daily?",
                    "Open Lessons Catalog"
                ]

        return {
            "answer": answer,
            "suggestions": suggestions,
            "source": f"Sahaayak AI ({language} Literacy Assistant)"
        }


# Singleton instance
ai_service = AIService()
