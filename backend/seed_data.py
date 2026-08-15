import logging
from sqlalchemy.orm import Session
from app.models.models import User, Lesson, Quiz, Achievement, OfficialLearning
from app.auth import get_password_hash

logger = logging.getLogger(__name__)

from app.database import Base, engine

def seed_initial_data(db: Session):
    Base.metadata.create_all(bind=engine)

    # --- Seed Achievements ---
    if db.query(Achievement).count() == 0:
        logger.info("Seeding default achievements...")
        achievements = [
            Achievement(code="FIRST_LESSON", name="First Steps", description="Completed your very first lesson on Sahaayak!", icon="🌱", criteria_type="lessons_count", criteria_value=1, xp_reward=50),
            Achievement(code="STREAK_3", name="Consistency Champion", description="Maintained a 3-day learning streak!", icon="🔥", criteria_type="streak_count", criteria_value=3, xp_reward=100),
            Achievement(code="STREAK_7", name="Week Warrior", description="Maintained a 7-day learning streak!", icon="⚡", criteria_type="streak_count", criteria_value=7, xp_reward=200),
            Achievement(code="PERFECT_QUIZ", name="Quiz Master", description="Scored 100% on a practice quiz!", icon="🎯", criteria_type="score_threshold", criteria_value=100, xp_reward=75),
            Achievement(code="VOICE_HERO", name="Clear Voice", description="Achieved over 90% pronunciation accuracy!", icon="🎙️", criteria_type="score_threshold", criteria_value=90, xp_reward=100),
            Achievement(code="LEVEL_UP", name="Level Up", description="Graduated to a higher literacy tier!", icon="🚀", criteria_type="manual", criteria_value=0, xp_reward=150),
            Achievement(code="XP_100", name="Century Club", description="Earned 100 XP total!", icon="💯", criteria_type="xp_threshold", criteria_value=100, xp_reward=50),
            Achievement(code="XP_500", name="Knowledge Seeker", description="Earned 500 XP total!", icon="📚", criteria_type="xp_threshold", criteria_value=500, xp_reward=100),
            Achievement(code="LESSONS_5", name="Dedicated Learner", description="Completed 5 lessons!", icon="📖", criteria_type="lessons_count", criteria_value=5, xp_reward=75),
            Achievement(code="LESSONS_10", name="Literacy Champion", description="Completed 10 lessons!", icon="🏆", criteria_type="lessons_count", criteria_value=10, xp_reward=150),
            Achievement(code="ALPHABET_MASTER", name="Alphabet Master", description="Mastered the Alphabet & Sounds lesson!", icon="🔤", criteria_type="manual", criteria_value=0, xp_reward=50),
        ]
        db.add_all(achievements)
        db.commit()

    # --- Seed Admin User ---
    if db.query(User).filter(User.email == "admin@sahaayak.org").count() == 0:
        logger.info("Seeding default Admin user (admin@sahaayak.org / admin123)...")
        admin = User(
            full_name="Sahaayak Administrator",
            email="admin@sahaayak.org",
            hashed_password=get_password_hash("admin123"),
            native_language="Hindi",
            learning_language="English",
            role="Admin",
            current_level="Advanced",
            is_onboarded=True,
            xp=500,
            streak_days=7
        )
        db.add(admin)
        db.commit()

    # --- Seed Lessons ---
    if db.query(Lesson).count() == 0:
        logger.info("Seeding sample literacy lessons...")
        lessons = [
            # English Lessons - Beginner
            Lesson(
                title="The Alphabet and Sounds",
                description="Learn the 26 letters of the English alphabet and core vowel and consonant sounds.",
                target_language="English",
                native_language="Hindi",
                level="Beginner",
                category="Alphabet",
                order_index=1,
                estimated_minutes=10,
                reading_material="The English alphabet has 26 letters. The 5 vowels are A, E, I, O, U. Consonants are B, C, D, F, G, H, J, K, L, M, N, P, Q, R, S, T, V, W, X, Y, Z. Each letter produces distinct sounds.",
                examples=[
                    {"text": "A is for Apple", "translation": "ए से एप्पल (सेब)", "audio_url": ""},
                    {"text": "B is for Book", "translation": "बी से बुक (किताब)", "audio_url": ""},
                    {"text": "C is for Cat", "translation": "सी से कैट (बिल्ली)", "audio_url": ""},
                    {"text": "D is for Dog", "translation": "डी से डॉग (कुत्ता)", "audio_url": ""},
                    {"text": "E is for Elephant", "translation": "ई से एलिफ़ेंट (हाथी)", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Apple", "translation": "सेब", "meaning": "A sweet round fruit", "example": "I eat an apple daily."},
                    {"word": "Book", "translation": "किताब", "meaning": "Pages bound together to read", "example": "She is reading a book."},
                    {"word": "Cat", "translation": "बिल्ली", "meaning": "A small furry pet animal", "example": "The cat is sleeping."},
                    {"word": "Dog", "translation": "कुत्ता", "meaning": "A loyal pet animal", "example": "The dog is running."},
                    {"word": "Elephant", "translation": "हाथी", "meaning": "A very large animal with a trunk", "example": "The elephant is big."}
                ],
                xp_reward=20
            ),
            Lesson(
                title="Common Daily Words",
                description="Master everyday vocabulary for greeting people, family, and home.",
                target_language="English",
                native_language="Hindi",
                level="Beginner",
                category="Words",
                order_index=2,
                estimated_minutes=12,
                reading_material="Greeting people respectfully is key to good communication. Use Hello, Thank you, and Welcome. Family words include Mother, Father, Sister, Brother.",
                examples=[
                    {"text": "Hello, how are you?", "translation": "नमस्ते, आप कैसे हैं?", "audio_url": ""},
                    {"text": "Thank you very much.", "translation": "आपका बहुत-बहुत धन्यवाद।", "audio_url": ""},
                    {"text": "Good morning!", "translation": "सुप्रभात!", "audio_url": ""},
                    {"text": "Welcome to our home.", "translation": "हमारे घर में आपका स्वागत है।", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Hello", "translation": "नमस्ते", "meaning": "A friendly greeting", "example": "Hello, my name is Aarav."},
                    {"word": "Thank you", "translation": "धन्यवाद", "meaning": "Expression of gratitude", "example": "Thank you for your help."},
                    {"word": "Mother", "translation": "माँ", "meaning": "Female parent", "example": "My mother cooks food."},
                    {"word": "Father", "translation": "पिता", "meaning": "Male parent", "example": "My father works hard."}
                ],
                xp_reward=25
            ),
            Lesson(
                title="Constructing Simple Sentences",
                description="Learn how to put Subject, Verb, and Object together clearly.",
                target_language="English",
                native_language="Hindi",
                level="Beginner",
                category="Sentences",
                order_index=3,
                estimated_minutes=15,
                reading_material="A simple sentence needs a subject (who) and an action verb (what they do). The order in English is Subject + Verb + Object. Example: 'I read books.' Here 'I' is the subject, 'read' is the verb, and 'books' is the object.",
                examples=[
                    {"text": "I read books.", "translation": "मैं किताबें पढ़ता हूँ।", "audio_url": ""},
                    {"text": "We drink water.", "translation": "हम पानी पीते हैं।", "audio_url": ""},
                    {"text": "She plays games.", "translation": "वह खेल खेलती है।", "audio_url": ""},
                    {"text": "They go to school.", "translation": "वे स्कूल जाते हैं।", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Read", "translation": "पढ़ना", "meaning": "Look at and comprehend words", "example": "I read every morning."},
                    {"word": "Water", "translation": "पानी", "meaning": "Clear liquid essential for life", "example": "Drink fresh water."},
                    {"word": "School", "translation": "स्कूल", "meaning": "A place to learn", "example": "I go to school daily."}
                ],
                xp_reward=30
            ),
            Lesson(
                title="Reading Comprehension: The Village",
                description="Read a short story and answer questions to practice understanding.",
                target_language="English",
                native_language="Hindi",
                level="Beginner",
                category="Reading",
                order_index=4,
                estimated_minutes=15,
                reading_material="Aarav lives in a small village. Every morning, he walks to school. He loves reading books and playing with friends. His mother makes delicious food. His father works in the fields. In the evening, the whole family sits together and shares stories.",
                examples=[
                    {"text": "Aarav lives in a village.", "translation": "आरव एक गाँव में रहता है।", "audio_url": ""},
                    {"text": "He walks to school.", "translation": "वह स्कूल चलकर जाता है।", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Village", "translation": "गाँव", "meaning": "A small settlement in rural area", "example": "The village is peaceful."},
                    {"word": "Morning", "translation": "सुबह", "meaning": "Early part of the day", "example": "I wake up in the morning."},
                    {"word": "Evening", "translation": "शाम", "meaning": "Later part of the day", "example": "We play in the evening."}
                ],
                xp_reward=35
            ),
            Lesson(
                title="Everyday Conversations",
                description="Practice common dialogues used in daily life - at the shop, at home, and with friends.",
                target_language="English",
                native_language="Hindi",
                level="Intermediate",
                category="Conversation",
                order_index=5,
                estimated_minutes=20,
                reading_material="Conversations help us communicate. At a shop you might say: 'How much does this cost?' At home: 'Can you help me?' With friends: 'Let us play together!'",
                examples=[
                    {"text": "How much does this cost?", "translation": "इसका दाम क्या है?", "audio_url": ""},
                    {"text": "Can you help me please?", "translation": "क्या आप मेरी मदद कर सकते हैं?", "audio_url": ""},
                    {"text": "Let us play together!", "translation": "चलो साथ में खेलते हैं!", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Cost", "translation": "कीमत", "meaning": "The price of something", "example": "What is the cost of this book?"},
                    {"word": "Help", "translation": "मदद", "meaning": "To assist someone", "example": "Please help me with this."},
                    {"word": "Together", "translation": "साथ में", "meaning": "With each other", "example": "We study together."}
                ],
                xp_reward=40
            ),
            Lesson(
                title="Basic Grammar Rules",
                description="Understand nouns, verbs, adjectives, and how to use them in sentences.",
                target_language="English",
                native_language="Hindi",
                level="Intermediate",
                category="Grammar",
                order_index=6,
                estimated_minutes=20,
                reading_material="Nouns are naming words (dog, city, book). Verbs are action words (run, eat, read). Adjectives describe nouns (big dog, red car, good book). Adverbs describe verbs (run quickly, eat slowly).",
                examples=[
                    {"text": "The big dog runs quickly.", "translation": "बड़ा कुत्ता तेज़ी से दौड़ता है।", "audio_url": ""},
                    {"text": "She reads a good book.", "translation": "वह एक अच्छी किताब पढ़ती है।", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Noun", "translation": "संज्ञा", "meaning": "A word that names a person, place, or thing", "example": "Dog is a noun."},
                    {"word": "Verb", "translation": "क्रिया", "meaning": "An action word", "example": "Run is a verb."},
                    {"word": "Adjective", "translation": "विशेषण", "meaning": "A word that describes a noun", "example": "Big is an adjective."}
                ],
                xp_reward=35
            ),
        ]
        db.add_all(lessons)
        db.commit()

        # --- Seed Quizzes ---
        logger.info("Seeding quizzes for lessons...")
        
        # Quizzes for Lesson 1: Alphabets & Sounds
        lesson1 = db.query(Lesson).filter(Lesson.order_index == 1, Lesson.target_language == "English").first()
        if lesson1:
            quizzes_l1 = [
                Quiz(lesson_id=lesson1.id, quiz_type="mcq", question="Which letter is this? A", options=["A", "B", "C", "D"], correct_answer="A", explanation="The letter displayed is 'A', the first letter of the English alphabet.", difficulty="Easy", points=10),
                Quiz(lesson_id=lesson1.id, quiz_type="mcq", question="Which of the following letters is a vowel?", options=["B", "E", "K", "Z"], correct_answer="E", explanation="The 5 vowels in English are A, E, I, O, and U.", difficulty="Easy", points=10),
                Quiz(lesson_id=lesson1.id, quiz_type="sound", question="Listen to the sound 🔊: Which letter produces the sound 'Ah' (as in Apple)?", options=["A", "B", "C", "D"], correct_answer="A", explanation="The vowel 'A' produces the 'Ah' sound in 'Apple'.", difficulty="Easy", points=10),
                Quiz(lesson_id=lesson1.id, quiz_type="sound", question="Listen to the sound 🔊: Which letter produces the sound 'Buh' (as in Book)?", options=["A", "B", "C", "D"], correct_answer="B", explanation="The consonant 'B' produces the 'Buh' sound in 'Book'.", difficulty="Easy", points=10),
            ]
            db.add_all(quizzes_l1)

        # Quizzes for Lesson 2: Common Words
        lesson2 = db.query(Lesson).filter(Lesson.order_index == 2, Lesson.target_language == "English").first()
        if lesson2:
            quizzes_l2 = [
                Quiz(lesson_id=lesson2.id, quiz_type="mcq", question="What does 'Thank you' express?", options=["Anger", "Gratitude", "Sadness", "Fear"], correct_answer="Gratitude", explanation="'Thank you' is used to express gratitude or thanks.", difficulty="Easy", points=10),
                Quiz(lesson_id=lesson2.id, quiz_type="mcq", question="Which word means 'नमस्ते' in English?", options=["Goodbye", "Hello", "Sorry", "Please"], correct_answer="Hello", explanation="'Hello' is the English greeting equivalent to 'नमस्ते'.", difficulty="Easy", points=10),
                Quiz(lesson_id=lesson2.id, quiz_type="fill_in_blanks", question="Good ______, how are you?", options=["morning", "night", "food", "book"], correct_answer="morning", explanation="'Good morning' is a common greeting.", difficulty="Easy", points=10),
            ]
            db.add_all(quizzes_l2)

        # Quizzes for Lesson 3: Sentences
        lesson3 = db.query(Lesson).filter(Lesson.order_index == 3, Lesson.target_language == "English").first()
        if lesson3:
            quizzes_l3 = [
                Quiz(lesson_id=lesson3.id, quiz_type="mcq", question="In the sentence 'I read books', what is the verb?", options=["I", "read", "books", "the"], correct_answer="read", explanation="'Read' is the action word (verb) in this sentence.", difficulty="Medium", points=10),
                Quiz(lesson_id=lesson3.id, quiz_type="mcq", question="What is the correct sentence order in English?", options=["Object + Subject + Verb", "Subject + Verb + Object", "Verb + Object + Subject", "Object + Verb + Subject"], correct_answer="Subject + Verb + Object", explanation="English follows Subject + Verb + Object order.", difficulty="Medium", points=10),
            ]
            db.add_all(quizzes_l3)

        # Quizzes for Lesson 4: Reading
        lesson4 = db.query(Lesson).filter(Lesson.order_index == 4, Lesson.target_language == "English").first()
        if lesson4:
            quizzes_l4 = [
                Quiz(lesson_id=lesson4.id, quiz_type="mcq", question="Where does Aarav live?", options=["In a city", "In a village", "In a forest", "In a palace"], correct_answer="In a village", explanation="The story says 'Aarav lives in a small village.'", difficulty="Easy", points=10),
                Quiz(lesson_id=lesson4.id, quiz_type="mcq", question="What does Aarav love doing?", options=["Swimming", "Reading books", "Cooking", "Driving"], correct_answer="Reading books", explanation="The story says 'He loves reading books.'", difficulty="Easy", points=10),
            ]
            db.add_all(quizzes_l4)

        db.commit()

    # --- Seed Official Learning Resources ---
    if db.query(OfficialLearning).count() == 0:
        logger.info("Seeding official learning resources...")
        resources = [
            OfficialLearning(
                title="How to Read Faster",
                description="Tips and techniques to improve your reading speed while maintaining comprehension.",
                content="Reading faster starts with practice. Try these steps:\n1. Use your finger to guide your eyes.\n2. Don't read word by word - read groups of words.\n3. Reduce sub-vocalization (saying words in your head).\n4. Practice with easy texts first.\n5. Time yourself and track improvement.",
                category="Reading", difficulty="Beginner", duration_minutes=5, language="English", icon="📖"
            ),
            OfficialLearning(
                title="Building Vocabulary Daily",
                description="Learn 5 new words every day using simple memorization techniques.",
                content="Vocabulary grows with daily practice:\n1. Write 5 new words each day.\n2. Use each word in a sentence.\n3. Review yesterday's words before learning new ones.\n4. Use flashcards or our vocabulary cards.\n5. Try to use new words in conversation.",
                category="Vocabulary", difficulty="Beginner", duration_minutes=5, language="English", icon="📝"
            ),
            OfficialLearning(
                title="Mastering English Pronunciation",
                description="Techniques for clear and confident English pronunciation.",
                content="Pronunciation tips:\n1. Listen to native speakers and repeat.\n2. Record yourself and compare.\n3. Focus on vowel sounds first.\n4. Practice tongue twisters.\n5. Use our Voice Practice feature daily.",
                category="Speaking", difficulty="Beginner", duration_minutes=8, language="English", icon="🎙️"
            ),
            OfficialLearning(
                title="Writing Simple Paragraphs",
                description="Learn to organize your thoughts into clear, structured paragraphs.",
                content="A good paragraph has:\n1. A topic sentence (main idea).\n2. Supporting sentences (details and examples).\n3. A concluding sentence (summary).\n\nStart with 3-sentence paragraphs and gradually increase to 5-7 sentences.",
                category="Writing", difficulty="Intermediate", duration_minutes=10, language="English", icon="✍️"
            ),
            OfficialLearning(
                title="Understanding English Grammar Basics",
                description="A beginner-friendly guide to nouns, verbs, adjectives, and sentence structure.",
                content="Grammar is the set of rules for a language:\n1. Nouns name things (dog, book, city).\n2. Verbs show actions (run, eat, read).\n3. Adjectives describe nouns (big, red, happy).\n4. Sentences need at least a subject and a verb.\n5. Questions often start with Who, What, Where, When, Why, How.",
                category="Grammar", difficulty="Beginner", duration_minutes=7, language="English", icon="📐"
            ),
        ]
        db.add_all(resources)
        db.commit()

    logger.info("Database seeding completed successfully!")

if __name__ == "__main__":
    from app.database import SessionLocal
    db = SessionLocal()
    seed_initial_data(db)
    db.close()
    print("Database seeded successfully!")
