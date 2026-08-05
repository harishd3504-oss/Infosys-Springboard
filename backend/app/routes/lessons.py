from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import User, Lesson, UserLesson, Quiz, UserAchievement, Achievement, ProgressReport
from app.schemas.schemas import LessonOut, LessonDetailOut
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/lessons", tags=["Lessons"])

@router.get("", response_model=List[LessonOut])
def get_lessons(
    category: Optional[str] = None,
    level: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Lesson).filter(Lesson.target_language == current_user.learning_language)
    if category:
        query = query.filter(Lesson.category == category)
    if level:
        query = query.filter(Lesson.level == level)
    
    lessons = query.order_index_by(Lesson.order_index).all() if hasattr(query, 'order_index_by') else query.order_by(Lesson.order_index).all()
    return lessons

@router.get("/{lesson_id}", response_model=LessonDetailOut)
def get_lesson_detail(
    lesson_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    quizzes = db.query(Quiz).filter(Quiz.lesson_id == lesson.id).all()
    
    quiz_data = []
    for q in quizzes:
        quiz_data.append({
            "id": q.id,
            "quiz_type": q.quiz_type,
            "question": q.question,
            "options": q.options,
            "correct_answer": q.correct_answer,
            "explanation": q.explanation
        })

    return {
        "id": lesson.id,
        "title": lesson.title,
        "description": lesson.description,
        "target_language": lesson.target_language,
        "native_language": lesson.native_language,
        "level": lesson.level,
        "category": lesson.category,
        "order_index": lesson.order_index,
        "reading_material": lesson.reading_material,
        "examples": lesson.examples or [],
        "vocabulary_cards": lesson.vocabulary_cards or [],
        "xp_reward": lesson.xp_reward,
        "quizzes": quiz_data
    }

@router.post("/{lesson_id}/complete")
def complete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    # Record completion
    user_lesson = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id,
        UserLesson.lesson_id == lesson.id
    ).first()

    if not user_lesson:
        user_lesson = UserLesson(
            user_id=current_user.id,
            lesson_id=lesson.id,
            status="completed",
            score=100.0
        )
        db.add(user_lesson)
    else:
        user_lesson.status = "completed"

    # Reward XP & Streak
    current_user.xp += lesson.xp_reward
    current_user.streak_days += 1

    # Update progress report
    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        progress.lessons_completed += 1
        progress.xp_earned += lesson.xp_reward

    # Unlock First Lesson Achievement
    first_ach = db.query(Achievement).filter(Achievement.code == "FIRST_LESSON").first()
    if first_ach:
        already = db.query(UserAchievement).filter(
            UserAchievement.user_id == current_user.id,
            UserAchievement.achievement_id == first_ach.id
        ).first()
        if not already:
            db.add(UserAchievement(user_id=current_user.id, achievement_id=first_ach.id))

    db.commit()

    return {
        "message": "Lesson completed successfully!",
        "xp_earned": lesson.xp_reward,
        "total_xp": current_user.xp,
        "streak_days": current_user.streak_days
    }
