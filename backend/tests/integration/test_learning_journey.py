"""
Integration Test Suite for User Learning Progression, XP Rewards, and Achievement Unlocking.
"""
import pytest
from app.models.models import User, Lesson, UserLesson, Achievement, UserAchievement, Notification
from app.routes.lessons import check_and_unlock_achievements


@pytest.mark.integration
def test_dynamic_learning_path_progression(db_session, test_user, sample_lesson):
    """
    [INT-03] Integration: User completes a lesson, awards XP, and tracks completion.
    Arrange: Uncompleted lesson and test user.
    Act: Mark UserLesson completed and update XP.
    Assert: UserLesson is stored with status 'completed', user XP increases appropriately.
    """
    initial_xp = test_user.xp
    user_lesson = UserLesson(
        user_id=test_user.id,
        lesson_id=sample_lesson.id,
        status="completed",
        score=100.0
    )
    db_session.add(user_lesson)
    test_user.xp += sample_lesson.xp_reward
    db_session.commit()

    db_session.refresh(test_user)
    assert test_user.xp == initial_xp + sample_lesson.xp_reward
    
    saved_ul = db_session.query(UserLesson).filter(
        UserLesson.user_id == test_user.id, 
        UserLesson.lesson_id == sample_lesson.id
    ).first()
    assert saved_ul.status == "completed"


@pytest.mark.integration
def test_achievement_unlock_logic(db_session, test_user, sample_lesson):
    """
    [INT-04] Integration: Completing milestone unlocks achievement and generates user notification.
    Arrange: Achievement criterion (1 lesson completed) and completed UserLesson.
    Act: Call check_and_unlock_achievements helper.
    Assert: UserAchievement is created, bonus XP awarded, and notification generated.
    """
    user_lesson = UserLesson(
        user_id=test_user.id,
        lesson_id=sample_lesson.id,
        status="completed",
        score=100.0
    )
    db_session.add(user_lesson)
    db_session.commit()

    initial_xp = test_user.xp
    unlocked = check_and_unlock_achievements(db_session, test_user)

    assert len(unlocked) >= 1
    assert any(a.code == "first_words" for a in unlocked)
    assert test_user.xp > initial_xp

    # Verify notification created
    notif = db_session.query(Notification).filter(Notification.user_id == test_user.id).first()
    assert notif is not None
    assert "Achievement Unlocked" in notif.title
