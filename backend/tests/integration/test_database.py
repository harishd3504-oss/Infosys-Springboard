"""
Integration Test Suite for Database Models, ORM Relationships, and Cascades.
"""
import pytest
from app.models.models import User, ProgressReport, Lesson, UserLesson, Quiz, QuizAttempt, LessonAttempt, LessonAnswer
from app.auth import get_password_hash


@pytest.mark.integration
def test_user_progress_relationship_cascade(db_session):
    """
    [INT-01] Integration: User and ProgressReport relationship and cascade behavior.
    Arrange: Create new User entity with associated ProgressReport in isolated test DB.
    Act: Persist entities and verify relationship navigation, then delete user.
    Assert: ProgressReport is automatically deleted when parent User is deleted (cascade delete).
    """
    user = User(
        full_name="Cascade User",
        email="cascade@sahaayak.org",
        hashed_password=get_password_hash("Password123!"),
        native_language="Hindi",
        learning_language="English"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    progress = ProgressReport(user_id=user.id, speaking_proficiency=80.0)
    db_session.add(progress)
    db_session.commit()

    # Verify query navigation
    fetched = db_session.query(User).filter(User.id == user.id).first()
    assert len(fetched.progress_reports) == 1
    assert fetched.progress_reports[0].speaking_proficiency == 80.0

    # Delete User and verify cascade
    db_session.delete(fetched)
    db_session.commit()

    assert db_session.query(ProgressReport).filter(ProgressReport.user_id == user.id).first() is None


@pytest.mark.integration
def test_lesson_quiz_attempt_persistence(db_session, test_user, sample_lesson):
    """
    [INT-02] Integration: Recording lesson quiz attempts, user answers, and score calculation.
    Arrange: Lesson with associated Quiz question.
    Act: Record a LessonAttempt with nested LessonAnswer.
    Assert: Attempt score and answer correctness are persisted accurately in database.
    """
    quiz = db_session.query(Quiz).filter(Quiz.lesson_id == sample_lesson.id).first()
    assert quiz is not None

    attempt = LessonAttempt(
        user_id=test_user.id,
        lesson_id=sample_lesson.id,
        score=10.0,
        max_score=10.0,
        percentage=100.0,
        correct_count=1,
        wrong_count=0,
        time_taken_seconds=30,
        xp_earned=25
    )
    db_session.add(attempt)
    db_session.commit()
    db_session.refresh(attempt)

    answer = LessonAnswer(
        attempt_id=attempt.id,
        quiz_id=quiz.id,
        question_text=quiz.question,
        user_answer="Hello / Respectful Greeting",
        correct_answer=quiz.correct_answer,
        is_correct=True,
        points_earned=10
    )
    db_session.add(answer)
    db_session.commit()

    # Assert relations
    saved_attempt = db_session.query(LessonAttempt).filter(LessonAttempt.id == attempt.id).first()
    assert len(saved_attempt.answers) == 1
    assert saved_attempt.answers[0].is_correct is True
