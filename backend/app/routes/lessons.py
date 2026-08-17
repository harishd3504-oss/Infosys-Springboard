from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.database import get_db
from app.models.models import (
    User, Lesson, UserLesson, Quiz, UserAchievement, Achievement, 
    ProgressReport, LessonAttempt, LessonAnswer, Notification
)
from app.schemas.schemas import (
    LessonOut, LessonDetailOut, LessonAttemptSubmit, LessonAttemptOut
)
from app.middleware.auth_middleware import get_current_user
from app.routes.notifications import create_notification

router = APIRouter(prefix="/lessons", tags=["Lessons"])


def check_and_unlock_achievements(db: Session, user: User):
    """Helper to evaluate and grant achievements based on user metrics."""
    unlocked = []
    
    # 1. First lesson
    completed_count = db.query(UserLesson).filter(
        UserLesson.user_id == user.id, 
        UserLesson.status == "completed"
    ).count()
    
    achievements = db.query(Achievement).all()
    user_ach_ids = set(
        ua.achievement_id for ua in db.query(UserAchievement).filter(
            UserAchievement.user_id == user.id
        ).all()
    )

    for ach in achievements:
        if ach.id in user_ach_ids:
            continue
            
        should_unlock = False
        if ach.criteria_type == "lessons_count" and completed_count >= ach.criteria_value:
            should_unlock = True
        elif ach.criteria_type == "streak_count" and user.streak_days >= ach.criteria_value:
            should_unlock = True
        elif ach.criteria_type == "xp_threshold" and user.xp >= ach.criteria_value:
            should_unlock = True

        if should_unlock:
            db.add(UserAchievement(user_id=user.id, achievement_id=ach.id))
            user.xp += ach.xp_reward
            unlocked.append(ach)
            # Create notification
            create_notification(
                db, 
                user_id=user.id, 
                type="achievement", 
                title=f"Achievement Unlocked: {ach.name}!", 
                message=f"You earned the '{ach.name}' badge and +{ach.xp_reward} XP! {ach.description}", 
                icon=ach.icon
            )

    return unlocked


@router.get("", response_model=List[LessonOut])
def get_lessons(
    category: Optional[str] = None,
    level: Optional[str] = None,
    language: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user_lang = language or current_user.learning_language or "English"
    query = db.query(Lesson).filter(Lesson.target_language == user_lang)
    if category and category.lower() != "all":
        cat_lower = category.lower()
        if cat_lower == "words":
            query = query.filter((Lesson.category.ilike("%words%")) | (Lesson.category.ilike("%vocabulary%")))
        elif cat_lower == "vocabulary":
            query = query.filter((Lesson.category.ilike("%vocabulary%")) | (Lesson.category.ilike("%words%")))
        else:
            query = query.filter(Lesson.category.ilike(f"%{category}%"))
    if level and level.lower() != "all":
        query = query.filter(Lesson.level.ilike(f"%{level}%"))
    
    lessons = query.order_by(Lesson.order_index).all()

    # Fallback to English only if no lessons exist at all for that language
    if not lessons and user_lang != "English":
        fallback = db.query(Lesson).filter(Lesson.target_language == "English")
        if category and category.lower() != "all":
            cat_lower = category.lower()
            if cat_lower == "words":
                fallback = fallback.filter((Lesson.category.ilike("%words%")) | (Lesson.category.ilike("%vocabulary%")))
            elif cat_lower == "vocabulary":
                fallback = fallback.filter((Lesson.category.ilike("%vocabulary%")) | (Lesson.category.ilike("%words%")))
            else:
                fallback = fallback.filter(Lesson.category.ilike(f"%{category}%"))
        if level and level.lower() != "all":
            fallback = fallback.filter(Lesson.level.ilike(f"%{level}%"))
        lessons = fallback.order_by(Lesson.order_index).all()

    # Fetch user completion statuses
    user_lessons = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id
    ).all()
    status_map = {ul.lesson_id: ul.status for ul in user_lessons}

    result = []
    for l in lessons:
        stat = status_map.get(l.id, "not_started")
        result.append(LessonOut(
            id=l.id,
            title=l.title,
            description=l.description,
            target_language=l.target_language,
            native_language=l.native_language,
            level=l.level,
            category=l.category,
            order_index=l.order_index,
            xp_reward=l.xp_reward,
            is_completed=(stat == "completed"),
            status=stat
        ))

    return result


@router.get("/recommendations")
def get_lesson_recommendations(
    language: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get personalized lesson recommendations."""
    target_lang = language or current_user.learning_language or "English"
    completed_ids = set(
        ul.lesson_id for ul in db.query(UserLesson).filter(
            UserLesson.user_id == current_user.id,
            UserLesson.status == "completed"
        ).all()
    )

    all_lessons = db.query(Lesson).filter(
        Lesson.target_language == target_lang
    ).order_by(Lesson.order_index).all()

    recommended = [l for l in all_lessons if l.id not in completed_ids]
    if not recommended:
        recommended = all_lessons[:3]

    return {
        "recommended_lessons": [
            {
                "id": l.id,
                "title": l.title,
                "description": l.description,
                "category": l.category,
                "level": l.level,
                "xp_reward": l.xp_reward,
                "is_completed": (l.id in completed_ids)
            }
            for l in recommended[:3]
        ],
        "focus_areas": ["Alphabet Recognition", "Daily Vocabulary", "Sentence Construction"],
        "adaptive_notes": f"Personalized for {current_user.current_level or 'Beginner'} level learners."
    }


@router.get("/{lesson_id}", response_model=LessonDetailOut)
def get_lesson_detail(
    lesson_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    user_lesson = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id,
        UserLesson.lesson_id == lesson.id
    ).first()

    stat = user_lesson.status if user_lesson else "not_started"
    is_comp = (stat == "completed")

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
        "is_completed": is_comp,
        "status": stat,
        "quizzes": quiz_data
    }


@router.post("/{lesson_id}/attempt", response_model=LessonAttemptOut)
def submit_lesson_attempt(
    lesson_id: int,
    payload: LessonAttemptSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Submits answers for a lesson quiz / practice test.
    Calculates score, creates LessonAttempt and LessonAnswer rows,
    updates UserLesson, XP, streak, ProgressReport, unlocks badges & notifications.
    """
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    correct_count = 0
    wrong_count = 0
    detailed_results = []

    # Calculate scores
    for item in payload.answers:
        correct_ans = (item.correct_answer or "").strip()
        if not correct_ans and item.quiz_id:
            q_row = db.query(Quiz).filter(Quiz.id == item.quiz_id).first()
            if q_row:
                correct_ans = (q_row.correct_answer or "").strip()
        is_correct = bool(correct_ans and (item.user_answer.strip().lower() == correct_ans.lower()))
        if is_correct:
            correct_count += 1
        else:
            wrong_count += 1

        detailed_results.append({
            "quiz_id": item.quiz_id,
            "question": item.question_text,
            "user_answer": item.user_answer,
            "correct_answer": correct_ans,
            "is_correct": is_correct
        })

    total_questions = max(len(payload.answers), 1)
    score = float(correct_count * 10)
    max_score = float(total_questions * 10)
    percentage = round((correct_count / total_questions) * 100, 1)

    # Base XP reward scaled by performance
    earned_xp = int(lesson.xp_reward * (percentage / 100.0))
    if percentage >= 80:
        earned_xp = lesson.xp_reward  # Full XP for good scores

    # 1. Create Lesson Attempt Record
    attempt = LessonAttempt(
        user_id=current_user.id,
        lesson_id=lesson.id,
        score=score,
        max_score=max_score,
        percentage=percentage,
        time_taken_seconds=payload.time_taken_seconds
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # 2. Save individual answers
    for item in payload.answers:
        valid_quiz_id = None
        if item.quiz_id:
            q_exists = db.query(Quiz).filter(Quiz.id == item.quiz_id).first()
            if q_exists:
                valid_quiz_id = item.quiz_id

        is_corr = bool(item.correct_answer and (item.user_answer.strip().lower() == item.correct_answer.strip().lower()))
        ans_record = LessonAnswer(
            attempt_id=attempt.id,
            quiz_id=valid_quiz_id,
            question_text=item.question_text,
            user_answer=item.user_answer,
            correct_answer=item.correct_answer,
            is_correct=is_corr
        )
        db.add(ans_record)

    # 3. Update UserLesson status
    user_lesson = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id,
        UserLesson.lesson_id == lesson.id
    ).first()

    if not user_lesson:
        user_lesson = UserLesson(
            user_id=current_user.id,
            lesson_id=lesson.id,
            status="completed" if percentage >= 50 else "in_progress",
            score=percentage
        )
        db.add(user_lesson)
    else:
        if percentage >= 50:
            user_lesson.status = "completed"
        user_lesson.score = max(user_lesson.score, percentage)

    # 4. Reward User XP and Streak
    current_user.xp += earned_xp
    current_user.streak_days = max(current_user.streak_days, 1)

    # 5. Update Progress Report
    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        progress.lessons_completed += 1
        progress.quizzes_taken += total_questions
        progress.xp_earned += earned_xp
        if progress.avg_quiz_score > 0:
            progress.avg_quiz_score = round((progress.avg_quiz_score + percentage) / 2.0, 1)
        else:
            progress.avg_quiz_score = percentage
        progress.reading_proficiency = min(100.0, progress.reading_proficiency + 2.5)

    # 6. Check Perfect Quiz Achievement
    if percentage == 100.0:
        perf_ach = db.query(Achievement).filter(Achievement.code == "PERFECT_QUIZ").first()
        if perf_ach:
            already = db.query(UserAchievement).filter(
                UserAchievement.user_id == current_user.id,
                UserAchievement.achievement_id == perf_ach.id
            ).first()
            if not already:
                db.add(UserAchievement(user_id=current_user.id, achievement_id=perf_ach.id))
                current_user.xp += perf_ach.xp_reward
                create_notification(
                    db,
                    user_id=current_user.id,
                    type="achievement",
                    title="Quiz Master Achievement!",
                    message="You achieved a perfect 100% score on a lesson quiz! +75 XP",
                    icon="🎯"
                )

    # 7. Check all other achievements
    check_and_unlock_achievements(db, current_user)

    # 8. Update Learning Plan Items if present
    try:
        from app.models.models import LearningPlan, LearningPlanItem
        active_plan = db.query(LearningPlan).filter(
            LearningPlan.user_id == current_user.id,
            LearningPlan.status == "active"
        ).first()
        if active_plan:
            # Mark corresponding lesson plan item as completed
            plan_items = db.query(LearningPlanItem).filter(
                LearningPlanItem.plan_id == active_plan.id,
                LearningPlanItem.status != "completed"
            ).all()
            for pi in plan_items:
                if pi.lesson_id == lesson.id or "lesson" in pi.title.lower():
                    pi.status = "completed"
                    pi.completed_at = datetime.utcnow()
                    break
    except Exception as e:
        logger.warning(f"Error updating learning plan item: {e}")

    # 9. Create completed lesson notification
    create_notification(
        db,
        user_id=current_user.id,
        type="lesson",
        title=f"Lesson Completed: {lesson.title}",
        message=f"Scored {percentage}% and earned +{earned_xp} XP!",
        icon="🏆"
    )

    db.commit()

    return {
        "id": attempt.id,
        "lesson_id": lesson.id,
        "score": score,
        "max_score": max_score,
        "percentage": percentage,
        "correct_count": correct_count,
        "wrong_count": wrong_count,
        "xp_earned": earned_xp,
        "results": detailed_results
    }


@router.get("/{lesson_id}/progress")
def get_user_lesson_progress(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's completion status and highest attempt score for a lesson."""
    user_lesson = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id,
        UserLesson.lesson_id == lesson_id
    ).first()

    attempts = db.query(LessonAttempt).filter(
        LessonAttempt.user_id == current_user.id,
        LessonAttempt.lesson_id == lesson_id
    ).order_by(LessonAttempt.score.desc()).all()

    return {
        "lesson_id": lesson_id,
        "status": user_lesson.status if user_lesson else "not_started",
        "best_score": user_lesson.score if user_lesson else 0.0,
        "total_attempts": len(attempts),
        "latest_attempt_at": attempts[0].created_at.isoformat() if attempts else None
    }


@router.post("/{lesson_id}/complete")
def complete_lesson(
    lesson_id: int,
    payload: Dict[str, Any] = Body(default={}),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Legacy complete endpoint for simple completion."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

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

    current_user.xp += lesson.xp_reward
    current_user.streak_days = max(current_user.streak_days, 1)

    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        progress.lessons_completed += 1
        progress.xp_earned += lesson.xp_reward

    check_and_unlock_achievements(db, current_user)

    create_notification(
        db,
        user_id=current_user.id,
        type="lesson",
        title=f"Lesson Completed: {lesson.title}",
        message=f"You earned +{lesson.xp_reward} XP for finishing '{lesson.title}'!",
        icon="📖"
    )

    db.commit()

    return {
        "message": "Lesson completed successfully!",
        "xp_earned": lesson.xp_reward,
        "total_xp": current_user.xp,
        "streak_days": current_user.streak_days
    }

