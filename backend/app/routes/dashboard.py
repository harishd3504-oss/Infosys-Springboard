from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, Lesson, UserLesson, UserAchievement, Achievement, ProgressReport
from app.schemas.schemas import DashboardDataOut
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("", response_model=DashboardDataOut)
def get_dashboard_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Find next/recommended lesson
    completed_lesson_ids = [
        ul.lesson_id for ul in db.query(UserLesson).filter(
            UserLesson.user_id == current_user.id,
            UserLesson.status == "completed"
        ).all()
    ]

    all_lessons = db.query(Lesson).filter(
        Lesson.target_language == (current_user.learning_language or "English")
    ).order_by(Lesson.order_index).all()

    continue_lesson = None
    recommended_lesson = None

    for l in all_lessons:
        if l.id not in completed_lesson_ids:
            if not continue_lesson:
                continue_lesson = {
                    "id": l.id,
                    "title": l.title,
                    "category": l.category,
                    "level": l.level,
                    "description": l.description
                }
            elif not recommended_lesson:
                recommended_lesson = {
                    "id": l.id,
                    "title": l.title,
                    "category": l.category,
                    "level": l.level,
                    "description": l.description
                }
                break

    if not continue_lesson and all_lessons:
        continue_lesson = {
            "id": all_lessons[0].id,
            "title": all_lessons[0].title,
            "category": all_lessons[0].category,
            "level": all_lessons[0].level,
            "description": all_lessons[0].description
        }

    # Fetch User Achievements / Badges
    user_achievements = db.query(UserAchievement).filter(UserAchievement.user_id == current_user.id).all()
    badges = []
    for ua in user_achievements:
        ach = db.query(Achievement).filter(Achievement.id == ua.achievement_id).first()
        if ach:
            badges.append({
                "code": ach.code,
                "name": ach.name,
                "description": ach.description,
                "icon": ach.icon,
                "unlocked_at": ua.unlocked_at.strftime("%Y-%m-%d")
            })

    # Recent activity logs
    recent_activity = [
        {
            "type": "lesson",
            "title": "Completed Alphabet Basics",
            "date": "Today",
            "xp": "+20 XP"
        },
        {
            "type": "speaking",
            "title": "Voice Practice (Score 92%)",
            "date": "Yesterday",
            "xp": "+15 XP"
        }
    ]

    return {
        "user": current_user,
        "current_level": current_user.current_level or "Beginner",
        "learning_language": current_user.learning_language or "English",
        "continue_lesson": continue_lesson,
        "recommended_lesson": recommended_lesson,
        "xp": current_user.xp,
        "streak_days": current_user.streak_days,
        "recent_activity": recent_activity,
        "badges": badges
    }
