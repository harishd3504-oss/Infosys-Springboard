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

    # --- Seed Lessons & Quizzes (Multilingual across 10 languages) ---
    if db.query(Lesson).count() == 0:
        from seed_multilingual_lessons import seed_all_multilingual_lessons
        logger.info("Seeding multilingual lessons & quizzes across 10 languages...")
        seed_all_multilingual_lessons(db, force_clean=False)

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
