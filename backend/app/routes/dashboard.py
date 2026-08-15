from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.database import get_db
from app.models.models import (
    User, Lesson, UserLesson, UserAchievement, Achievement, 
    ProgressReport, LessonAttempt, VoiceRecording
)
from app.schemas.schemas import DashboardDataOut
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("", response_model=DashboardDataOut)
def get_dashboard_data(
    language: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Find completed lessons
    user_lessons = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id
    ).all()
    completed_lesson_ids = set(ul.lesson_id for ul in user_lessons if ul.status == "completed")

    # 2. Fetch lessons in user's learning language
    target_lang = language or current_user.learning_language or "English"
    all_lessons = db.query(Lesson).filter(
        Lesson.target_language == target_lang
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
                    "description": l.description,
                    "is_completed": False
                }
            elif not recommended_lesson:
                recommended_lesson = {
                    "id": l.id,
                    "title": l.title,
                    "category": l.category,
                    "level": l.level,
                    "description": l.description,
                    "is_completed": False
                }
                break

    total_lessons_count = len(all_lessons)
    completed_in_lang = len([l for l in all_lessons if l.id in completed_lesson_ids])
    all_completed = (total_lessons_count > 0 and completed_in_lang >= total_lessons_count)

    # 3. Badges / Achievements
    user_achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id
    ).all()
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

    # 4. Fetch dynamic recent activity
    recent_activity = []
    
    # Recent lesson attempts
    attempts = db.query(LessonAttempt).filter(
        LessonAttempt.user_id == current_user.id
    ).order_by(LessonAttempt.created_at.desc()).limit(5).all()

    for att in attempts:
        lesson = db.query(Lesson).filter(Lesson.id == att.lesson_id).first()
        lesson_title = lesson.title if lesson else "Literacy Lesson"
        
        time_diff = datetime.utcnow() - att.created_at
        if time_diff.days == 0:
            date_str = "Today"
        elif time_diff.days == 1:
            date_str = "Yesterday"
        else:
            date_str = f"{time_diff.days} days ago"

        recent_activity.append({
            "type": "lesson",
            "title": f"{lesson_title} (Score: {int(att.percentage)}%)",
            "date": date_str,
            "xp": f"+{int(att.score)} XP",
            "created_at": att.created_at
        })

    # Recent voice practices
    voice_recs = db.query(VoiceRecording).filter(
        VoiceRecording.user_id == current_user.id
    ).order_by(VoiceRecording.created_at.desc()).limit(5).all()

    for vr in voice_recs:
        time_diff = datetime.utcnow() - vr.created_at
        if time_diff.days == 0:
            date_str = "Today"
        elif time_diff.days == 1:
            date_str = "Yesterday"
        else:
            date_str = f"{time_diff.days} days ago"

        recent_activity.append({
            "type": "speaking",
            "title": f"Voice Practice: '{vr.target_text[:20]}...' ({int(vr.overall_score)}%)",
            "date": date_str,
            "xp": "+15 XP",
            "created_at": vr.created_at
        })

    # Sort combined activity by created_at descending
    recent_activity.sort(key=lambda x: x["created_at"], reverse=True)
    # Remove internal timestamp before returning
    formatted_activity = [
        {"type": a["type"], "title": a["title"], "date": a["date"], "xp": a["xp"]}
        for a in recent_activity[:5]
    ]

    # If no activity yet, provide friendly welcome item
    if not formatted_activity:
        formatted_activity = [
            {
                "type": "welcome",
                "title": "Welcome to Sahaayak! Start your first lesson to earn XP.",
                "date": "Today",
                "xp": "0 XP"
            }
        ]

    return {
        "user": current_user,
        "current_level": current_user.current_level or "Beginner",
        "learning_language": target_lang,
        "continue_lesson": continue_lesson,
        "recommended_lesson": recommended_lesson,
        "xp": current_user.xp,
        "streak_days": current_user.streak_days,
        "recent_activity": formatted_activity,
        "badges": badges,
        "all_completed": all_completed,
        "completed_lessons_count": completed_in_lang,
        "total_lessons_count": total_lessons_count
    }
