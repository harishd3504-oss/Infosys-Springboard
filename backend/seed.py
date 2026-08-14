from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
import models, auth

def seed_database():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        # 1. Achievements
        achievements_data = [
            {"code": "WELCOME", "name": "Namaste Learner", "description": "Joined BhashaVibe Indian Language Platform", "icon": "🚀", "xp_reward": 50},
            {"code": "FIRST_LESSON", "name": "First Step", "description": "Completed your first interactive lesson", "icon": "🎯", "xp_reward": 100},
            {"code": "VOICE_MASTER", "name": "Sarvam Voice Maestro", "description": "Achieved >85% score in Voice Assessment", "icon": "🎙️", "xp_reward": 150},
            {"code": "FIVE_LESSONS", "name": "Polyglot Path", "description": "Completed 5 lessons in Indian Languages", "icon": "⭐", "xp_reward": 200},
            {"code": "STREAK_3", "name": "On Fire", "description": "Maintained a 3-day learning streak", "icon": "🔥", "xp_reward": 120},
        ]
        for a in achievements_data:
            existing = db.query(models.Achievement).filter(models.Achievement.code == a["code"]).first()
            if not existing:
                db.add(models.Achievement(**a))
        db.commit()

        # 2. Initial Assessment Questions
        diagnostic_questions = [
            # Hindi
            {"language": "Hindi", "question": "'नमस्ते' (Namaste) का अर्थ क्या है?", "option_a": "Goodbye", "option_b": "Hello / Respectful Greeting", "option_c": "Thank you", "option_d": "Yes", "correct_answer": "B", "category": "Greetings"},
            {"language": "Hindi", "question": "चित्र में 'पानी' (Water) शब्द चुनिए:", "option_a": "रोटी", "option_b": "चाय", "option_c": "जल / पानी", "option_d": "दूध", "correct_answer": "C", "category": "Vocabulary"},
            {"language": "Hindi", "question": "'मेरा नाम ___ है' वाक्य पूरा करें:", "option_a": "कहते", "option_b": "किताब", "option_c": "राहुल", "option_d": "पसंद", "correct_answer": "C", "category": "Sentence"},
            {"language": "Hindi", "question": "'धन्यवाद' किस अवसर पर कहा जाता है?", "option_a": "आभार व्यक्त करने पर", "option_b": "सोते समय", "option_c": "क्रोध में", "option_d": "रास्ते में", "correct_answer": "A", "category": "Culture"},
            {"language": "Hindi", "question": "'आप कैसे हैं?' का सही उत्तर क्या है?", "option_a": "मैं ठीक हूँ", "option_b": "कल आना", "option_c": "गाड़ी चल रही है", "option_d": "नहीं", "correct_answer": "A", "category": "Conversation"},

            # Tamil
            {"language": "Tamil", "question": "'வணக்கம்' (Vanakkam) என்பதன் பொருள் என்ன?", "option_a": "வணக்கம் / Greeting", "option_b": "நன்றி / Thanks", "option_c": "பிரியாவிடை / Bye", "option_d": "ஆம் / Yes", "correct_answer": "A", "category": "Greetings"},
            {"language": "Tamil", "question": "'தண்ணீர்' என்பதன் பொருள் என்ன?", "option_a": "உணவு", "option_b": "நீர் / Water", "option_c": "காற்று", "option_d": "நெருப்பு", "correct_answer": "B", "category": "Vocabulary"},
            {"language": "Tamil", "question": "'என் பெயர் ___' வாக்கியத்தை பூர்த்தி செய்க:", "option_a": "அன்பு", "option_b": "மகிழ்ச்சி", "option_c": "கார்த்திக்", "option_d": "பள்ளி", "correct_answer": "C", "category": "Sentence"},

            # Telugu
            {"language": "Telugu", "question": "'నమస్కారం' (Namaskaram) యొక్క అర్థం ఏమిటి?", "option_a": "శుభోదయం / Hello", "option_b": "ధన్యవాదాలు", "option_c": "సెలవు", "option_d": "కాదు", "correct_answer": "A", "category": "Greetings"},
            {"language": "Telugu", "question": "'మంచిది' (Manchidi) అంటే ఏమిటి?", "option_a": "Good / All right", "option_b": "Bad", "option_c": "Stop", "option_d": "Run", "correct_answer": "A", "category": "Vocabulary"},
        ]

        for q in diagnostic_questions:
            existing = db.query(models.InitialAssessment).filter(
                models.InitialAssessment.language == q["language"],
                models.InitialAssessment.question == q["question"]
            ).first()
            if not existing:
                db.add(models.InitialAssessment(**q))
        db.commit()

        # 3. Lessons & Quizzes
        lessons_data = [
            # HINDI LESSONS
            {
                "language": "Hindi",
                "title": "पाठ 1: बुनियादी शब्द (Foundational Words)",
                "category": "Basics",
                "order_index": 1,
                "description": "Learn essential Hindi words, alphabet sounds, and basic etiquette.",
                "difficulty": "Easy",
                "estimated_minutes": 5,
                "quizzes": [
                    {
                        "quiz_type": "multiple_choice",
                        "prompt": "'नमस्ते' का सही अंग्रेजी अनुवाद क्या है?",
                        "option_a": "Good morning",
                        "option_b": "Hello / Greetings",
                        "option_c": "Sorry",
                        "option_d": "Welcome",
                        "correct_answer": "B",
                        "audio_script": "नमस्ते",
                        "explanation": "'नमस्ते' is a traditional Indian respectful greeting used to say Hello."
                    },
                    {
                        "quiz_type": "multiple_choice",
                        "prompt": "'हाँ' (Haan) और 'नहीं' (Nahi) में से 'Yes' के लिए क्या प्रयोग होता है?",
                        "option_a": "नहीं",
                        "option_b": "शायद",
                        "option_c": "हाँ",
                        "option_d": "कभी नहीं",
                        "correct_answer": "C",
                        "audio_script": "हाँ",
                        "explanation": "'हाँ' means Yes, and 'नहीं' means No in Hindi."
                    },
                    {
                        "quiz_type": "voice_repeat",
                        "prompt": "सर्वम AI वॉइस स्टूडियो में यह वाक्य बोलें: 'नमस्ते, मैं हिंदी सीख रहा हूँ'",
                        "option_a": "Listen & Repeat",
                        "option_b": "Skip",
                        "option_c": "Submit Voice",
                        "option_d": "Help",
                        "correct_answer": "A",
                        "audio_script": "नमस्ते, मैं हिंदी सीख रहा हूँ",
                        "explanation": "Practice saying: Namaste, main Hindi seekh raha hoon!"
                    }
                ]
            },
            {
                "language": "Hindi",
                "title": "पाठ 2: दैनिक बातचीत (Daily Conversations)",
                "category": "Conversation",
                "order_index": 2,
                "description": "Master simple conversation phrases for asking well-being and introductions.",
                "difficulty": "Easy",
                "estimated_minutes": 6,
                "quizzes": [
                    {
                        "quiz_type": "multiple_choice",
                        "prompt": "'आप कैसे हैं?' (Aap kaise hain?) का अर्थ क्या है?",
                        "option_a": "Where are you going?",
                        "option_b": "What is your name?",
                        "option_c": "How are you?",
                        "option_d": "What time is it?",
                        "correct_answer": "C",
                        "audio_script": "आप कैसे हैं?",
                        "explanation": "'आप कैसे हैं?' is used to ask How are you respectfully."
                    },
                    {
                        "quiz_type": "multiple_choice",
                        "prompt": "'मैं बहुत अच्छा हूँ' का अर्थ क्या है?",
                        "option_a": "I am very good",
                        "option_b": "I am hungry",
                        "option_c": "I am tired",
                        "option_d": "I don't know",
                        "correct_answer": "A",
                        "audio_script": "मैं बहुत अच्छा हूँ",
                        "explanation": "'मैं बहुत अच्छा हूँ' means I am very good / doing great."
                    }
                ]
            },
            {
                "language": "Hindi",
                "title": "पाठ 3: सर्वम वॉइस उच्चारण लैब (Sarvam Voice Lab)",
                "category": "Voice",
                "order_index": 3,
                "description": "Speech analysis module targeting accent clarity and phoneme precision.",
                "difficulty": "Medium",
                "estimated_minutes": 8,
                "quizzes": [
                    {
                        "quiz_type": "voice_repeat",
                        "prompt": "उच्चारण परखें: 'भारत एक महान देश है'",
                        "option_a": "Speak Now",
                        "option_b": "Listen Audio",
                        "option_c": "Record",
                        "option_d": "Finish",
                        "correct_answer": "A",
                        "audio_script": "भारत एक महान देश है",
                        "explanation": "Speak clearly into the microphone to get instant Sarvam AI Accent & Pronunciation feedback."
                    }
                ]
            },

            # TAMIL LESSONS
            {
                "language": "Tamil",
                "title": "பாடம் 1: தமிழ் அடிப்படைகள் (Tamil Foundations)",
                "category": "Basics",
                "order_index": 1,
                "description": "Learn basic Tamil greetings and core daily vocabulary.",
                "difficulty": "Easy",
                "estimated_minutes": 5,
                "quizzes": [
                    {
                        "quiz_type": "multiple_choice",
                        "prompt": "'நன்றி' (Nandri) என்பதன் ஆங்கில அர்த்தம் என்ன?",
                        "option_a": "Please",
                        "option_b": "Thank you",
                        "option_c": "Hello",
                        "option_d": "Goodbye",
                        "correct_answer": "B",
                        "audio_script": "நன்றி",
                        "explanation": "'நன்றி' means Thank you in Tamil."
                    }
                ]
            },

            # TELUGU LESSONS
            {
                "language": "Telugu",
                "title": "పాఠం 1: తెలుగు ప్రారంభం (Telugu Foundations)",
                "category": "Basics",
                "order_index": 1,
                "description": "Master essential Telugu greetings and numbers.",
                "difficulty": "Easy",
                "estimated_minutes": 5,
                "quizzes": [
                    {
                        "quiz_type": "multiple_choice",
                        "prompt": "'ధన్యవాదాలు' (Dhanyavadalu) అంటే ఏమిటి?",
                        "option_a": "Thank you",
                        "option_b": "Welcome",
                        "option_c": "Good morning",
                        "option_d": "Yes",
                        "correct_answer": "A",
                        "audio_script": "ధన్యవాదాలు",
                        "explanation": "'ధన్యవాదాలు' means Thank you in Telugu."
                    }
                ]
            }
        ]

        for l_data in lessons_data:
            quizzes = l_data.pop("quizzes")
            existing_lesson = db.query(models.Lesson).filter(
                models.Lesson.language == l_data["language"],
                models.Lesson.title == l_data["title"]
            ).first()
            if not existing_lesson:
                lesson = models.Lesson(**l_data)
                db.add(lesson)
                db.commit()
                db.refresh(lesson)

                for q_data in quizzes:
                    q_data["lesson_id"] = lesson.id
                    db.add(models.Quiz(**q_data))
                db.commit()

        # 4. Demo User
        demo_user = db.query(models.User).filter(models.User.email == "demo@bhashavibe.ai").first()
        if not demo_user:
            demo_user = models.User(
                email="demo@bhashavibe.ai",
                username="bhasha_hero",
                hashed_password=auth.hash_password("password123")
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)

            profile = models.UserProfile(
                user_id=demo_user.id,
                full_name="Aarav Sharma",
                selected_language="Hindi",
                level_tier="Intermediate",
                xp=350,
                streak_days=5,
                avatar_emoji="🦁"
            )
            db.add(profile)
            db.commit()

        print("[BhashaVibe Seed]: Database populated successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
