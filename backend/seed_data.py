import logging
from sqlalchemy.orm import Session
from app.models.models import User, Lesson, Quiz, Achievement
from app.auth import get_password_hash

logger = logging.getLogger(__name__)

from app.database import Base, engine

def seed_initial_data(db: Session):
    Base.metadata.create_all(bind=engine)
    # Check if achievements already exist
    if db.query(Achievement).count() == 0:
        logger.info("Seeding default achievements...")
        achievements = [
            Achievement(code="FIRST_LESSON", name="First Steps", description="Completed your very first lesson on Sahaayak!", icon="🌱", xp_reward=50),
            Achievement(code="STREAK_3", name="Consistency Champion", description="Maintained a 3-day learning streak!", icon="🔥", xp_reward=100),
            Achievement(code="PERFECT_QUIZ", name="Quiz Master", description="Scored 100% on a practice quiz!", icon="🎯", xp_reward=75),
            Achievement(code="VOICE_HERO", name="Clear Voice", description="Achieved over 90% pronunciation accuracy!", icon="🎙️", xp_reward=100),
            Achievement(code="LEVEL_UP", name="Level Up", description="Graduated to a higher literacy tier!", icon="🚀", xp_reward=150)
        ]
        db.add_all(achievements)
        db.commit()

    # Check if default admin user exists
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

    # Check if lessons exist
    if db.query(Lesson).count() == 0:
        logger.info("Seeding sample literacy lessons...")
        lessons = [
            # English Lessons
            Lesson(
                title="English Alphabets & Vowels",
                description="Learn the 26 letters of the English alphabet and core vowel sounds.",
                target_language="English",
                native_language="Hindi",
                level="Beginner",
                category="Alphabet",
                order_index=1,
                reading_material="The English alphabet has 26 letters. The vowels are A, E, I, O, U.",
                examples=[
                    {"text": "A is for Apple", "translation": "ए से एप्पल (सेब)", "audio_url": ""},
                    {"text": "B is for Book", "translation": "बी से बुक (किताब)", "audio_url": ""},
                    {"text": "C is for Cat", "translation": "सी से कैट (बिल्ली)", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Apple", "translation": "सेब", "meaning": "A sweet round fruit", "example": "I eat an apple daily."},
                    {"word": "Book", "translation": "किताब", "meaning": "Pages bound together to read", "example": "She is reading a book."}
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
                reading_material="Greeting people respectfully is key to good communication. Use Hello, Thank you, and Welcome.",
                examples=[
                    {"text": "Hello, how are you?", "translation": "नमस्ते, आप कैसे हैं?", "audio_url": ""},
                    {"text": "Thank you very much.", "translation": "आपका बहुत-बहुत धन्यवाद।", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Hello", "translation": "नमस्ते", "meaning": "A friendly greeting", "example": "Hello, my name is Aarav."},
                    {"word": "Thank you", "translation": "धन्यवाद", "meaning": "Expression of gratitude", "example": "Thank you for your help."}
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
                reading_material="A simple sentence needs a subject (who) and an action verb (what they do).",
                examples=[
                    {"text": "I read books.", "translation": "मैं किताबें पढ़ता हूँ।", "audio_url": ""},
                    {"text": "We drink water.", "translation": "हम पानी पीते हैं।", "audio_url": ""}
                ],
                vocabulary_cards=[
                    {"word": "Read", "translation": "पढ़ना", "meaning": "Look at and comprehend words", "example": "I read every morning."},
                    {"word": "Water", "translation": "पानी", "meaning": "Clear liquid essential for life", "example": "Drink fresh water."}
                ],
                xp_reward=30
            )
        ]
        db.add_all(lessons)
        db.commit()

        # Seed quizzes for first lesson
        first_lesson = db.query(Lesson).filter(Lesson.order_index == 1).first()
        if first_lesson:
            q1 = Quiz(
                lesson_id=first_lesson.id,
                quiz_type="mcq",
                question="Which of the following letters is a vowel?",
                options=["B", "E", "K", "Z"],
                correct_answer="E",
                explanation="The 5 vowels in English are A, E, I, O, and U.",
                difficulty="Easy"
            )
            q2 = Quiz(
                lesson_id=first_lesson.id,
                quiz_type="fill_in_blanks",
                question="Fill in the blank: 'A is for ______'",
                options=["Apple", "Banana", "Cat", "Dog"],
                correct_answer="Apple",
                explanation="A is the first letter of Apple.",
                difficulty="Easy"
            )
            db.add_all([q1, q2])
            db.commit()

if __name__ == "__main__":
    from app.database import SessionLocal
    db = SessionLocal()
    seed_initial_data(db)
    db.close()
    print("Database seeded successfully!")
