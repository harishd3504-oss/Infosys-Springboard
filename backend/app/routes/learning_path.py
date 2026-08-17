from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any, List
from app.database import get_db
from app.models.models import (
    User, LearningPath, Lesson, UserLesson, Assessment, 
    VoiceRecording, QuizAttempt, LessonAttempt, ProgressReport
)
from app.schemas.schemas import LearningPathOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/learning-path", tags=["Learning Path"])


def generate_personalized_targets_and_schedule(
    user: User,
    language: str,
    level: str,
    all_lessons: List[Lesson],
    completed_lesson_ids: set,
    assessment: Assessment,
    voice_records: List[VoiceRecording],
    quiz_attempts: List[QuizAttempt],
    lesson_attempts: List[LessonAttempt]
) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any], Dict[str, Any]]:
    """
    Dynamically generates personalized 'Today's Study Targets', 'Recommended Study Schedule',
    and 'Next Recommended Lesson' based on real database state.
    """
    total_lessons = len(all_lessons)
    completed_count = len(completed_lesson_ids)
    completion_pct = round((completed_count / total_lessons * 100.0), 1) if total_lessons > 0 else 0.0

    # 1. Identify Next Uncompleted Lesson
    next_lesson = None
    for l in all_lessons:
        if l.id not in completed_lesson_ids:
            next_lesson = l
            break

    # 2. Identify Weakest Skill Area from Assessment or Activity History
    weakest_skill = "Reading Comprehension"
    if assessment:
        skill_scores = {
            "Reading Comprehension": assessment.reading_score or 0.0,
            "Writing & Grammar": assessment.writing_score or 0.0,
            "Vocabulary & Lexicon": assessment.vocabulary_score or 0.0,
            "Listening Comprehension": assessment.listening_score or 0.0,
            "Speaking & Pronunciation": assessment.speaking_score or assessment.pronunciation_score or 0.0
        }
        weakest_skill = min(skill_scores, key=skill_scores.get)

    # 3. Dynamic "Today's Study Targets"
    targets = []

    # Target 1: Core Lesson Activity
    if next_lesson:
        targets.append({
            "id": "target_lesson",
            "title": f"Complete Lesson {next_lesson.order_index}: {next_lesson.title}",
            "description": f"Master {next_lesson.category} in {language} (+{next_lesson.xp_reward} XP)",
            "target_type": "lesson",
            "lesson_id": next_lesson.id,
            "is_completed": False,
            "xp_reward": next_lesson.xp_reward,
            "action_text": "Start Lesson",
            "action_url": f"/lessons/{next_lesson.id}"
        })
    else:
        # User completed all curriculum lessons
        targets.append({
            "id": "target_lesson_all_done",
            "title": f"All {language} Curriculum Lessons Mastered!",
            "description": "Outstanding work! Review completed lessons to maintain fluency (+50 XP)",
            "target_type": "lesson",
            "lesson_id": all_lessons[0].id if all_lessons else None,
            "is_completed": True,
            "xp_reward": 50,
            "action_text": "Review Lessons",
            "action_url": "/lessons"
        })

    # Target 2: Speaking & Voice Practice Target (Personalized by Speech History)
    voice_count = len(voice_records)
    target_voice_goal = 3 if level == "Beginner" else 5
    voice_completed = voice_count >= target_voice_goal
    targets.append({
        "id": "target_voice",
        "title": f"Practice {target_voice_goal} Speaking Exercises in {language}",
        "description": f"Voice Practice: {min(voice_count, target_voice_goal)} / {target_voice_goal} completed",
        "target_type": "voice",
        "is_completed": voice_completed,
        "current_count": voice_count,
        "target_count": target_voice_goal,
        "xp_reward": 30,
        "action_text": "Voice Practice",
        "action_url": f"/lessons/{next_lesson.id}" if next_lesson else "/lessons"
    })

    # Target 3: Diagnostic / Quiz Mastery Target
    best_score = 0.0
    if quiz_attempts:
        best_score = max(best_score, max(q.score for q in quiz_attempts))
    if lesson_attempts:
        best_score = max(best_score, max(a.percentage for a in lesson_attempts))
    
    quiz_target_completed = (best_score >= 80.0) or (assessment is not None and assessment.total_score >= 80.0)
    quiz_title = f"Score 80%+ on {next_lesson.category if next_lesson else 'Literacy'} Quiz"
    if not assessment:
        quiz_title = f"Complete Initial Diagnostic Assessment in {language}"

    targets.append({
        "id": "target_quiz",
        "title": quiz_title,
        "description": f"Best Score: {best_score}% / 80% Required (+25 XP)",
        "target_type": "quiz",
        "is_completed": quiz_target_completed,
        "current_score": best_score,
        "target_score": 80.0,
        "xp_reward": 25,
        "action_text": "Take Quiz" if assessment else "Take Assessment",
        "action_url": f"/lessons/{next_lesson.id}" if next_lesson else "/assessment"
    })

    # Target 4: Daily XP Milestone Target
    daily_xp_goal = 40 if level == "Beginner" else (60 if level == "Intermediate" else 80)
    xp_completed = user.xp >= daily_xp_goal
    targets.append({
        "id": "target_xp",
        "title": f"Earn Daily Milestone: {daily_xp_goal} XP",
        "description": f"Current Total XP: {user.xp} XP ({min(user.xp, daily_xp_goal)} / {daily_xp_goal})",
        "target_type": "xp",
        "is_completed": xp_completed,
        "current_xp": user.xp,
        "target_xp": daily_xp_goal,
        "xp_reward": 20,
        "action_text": "Earn XP",
        "action_url": f"/lessons/{next_lesson.id}" if next_lesson else "/lessons"
    })

    # 4. Dynamic "Recommended Study Schedule" based on Language, Level & Weak Skill
    today_weekday = datetime.now().weekday() # 0 = Mon, 1 = Tue, 2 = Wed, 3 = Thu, 4 = Fri, 5 = Sat, 6 = Sun

    schedule = []
    if level == "Beginner":
        schedule = [
            {
                "days": "Monday - Tuesday",
                "days_key": "scheduleMonTue",
                "topic": f"Foundational Alphabets & Phonics ({language})",
                "topic_key": "scheduleMonTueTopic",
                "focus": f"Master letter forms, vowel markers, and phoneme sounds in {language}.",
                "duration": "15-20 mins / day",
                "is_active_today": today_weekday in [0, 1]
            },
            {
                "days": "Wednesday - Thursday",
                "days_key": "scheduleWedThu",
                "topic": f"Essential Sight Words & Vocabulary ({language})",
                "topic_key": "scheduleWedThuTopic",
                "focus": "Learn high-frequency daily words, objects, and numbers.",
                "duration": "15-20 mins / day",
                "is_active_today": today_weekday in [2, 3]
            },
            {
                "days": "Friday - Saturday",
                "days_key": "scheduleFriSat",
                "topic": f"Voice Practice & Pronunciation ({language})",
                "topic_key": "scheduleFriTopic",
                "focus": "Record voice exercises with Sarvam AI feedback.",
                "duration": "15 mins / day",
                "is_active_today": today_weekday in [4, 5]
            },
            {
                "days": "Sunday",
                "days_key": "scheduleSun",
                "topic": "Weekly Diagnostic Review & Quiz",
                "topic_key": "scheduleSunTopic",
                "focus": "Review learned concepts, preserve learning streak, and earn XP badges.",
                "duration": "20 mins",
                "is_active_today": today_weekday == 6
            }
        ]
    elif level == "Intermediate":
        schedule = [
            {
                "days": "Monday - Tuesday",
                "days_key": "scheduleMonTue",
                "topic": f"Grammar & Sentence Formulation ({language})",
                "topic_key": "scheduleMonTueTopic",
                "focus": "Verb tenses, pronouns, gender agreements, and sentence structures.",
                "duration": "20-25 mins / day",
                "is_active_today": today_weekday in [0, 1]
            },
            {
                "days": "Wednesday - Thursday",
                "days_key": "scheduleWedThu",
                "topic": f"Conversational Dialogue & Everyday Scenarios ({language})",
                "topic_key": "scheduleWedThuTopic",
                "focus": "Market, workplace, and travel situational dialogues.",
                "duration": "20 mins / day",
                "is_active_today": today_weekday in [2, 3]
            },
            {
                "days": "Friday - Saturday",
                "days_key": "scheduleFriSat",
                "topic": f"Listening Comprehension & Speech Accent Tuning",
                "topic_key": "scheduleFriTopic",
                "focus": "Audio story comprehension and pronunciation analysis.",
                "duration": "20 mins / day",
                "is_active_today": today_weekday in [4, 5]
            },
            {
                "days": "Sunday",
                "days_key": "scheduleSun",
                "topic": "Adaptive Assessment & Milestone Challenge",
                "topic_key": "scheduleSunTopic",
                "focus": "Evaluate week's progress and unlock next-level modules.",
                "duration": "25 mins",
                "is_active_today": today_weekday == 6
            }
        ]
    else: # Advanced
        schedule = [
            {
                "days": "Monday - Tuesday",
                "days_key": "scheduleMonTue",
                "topic": f"Advanced Reading Comprehension & Literature ({language})",
                "topic_key": "scheduleMonTueTopic",
                "focus": "Analyze articles, formal documents, and rich prose.",
                "duration": "25 mins / day",
                "is_active_today": today_weekday in [0, 1]
            },
            {
                "days": "Wednesday - Thursday",
                "days_key": "scheduleWedThu",
                "topic": f"Spontaneous Discourse & Accent Articulation ({language})",
                "topic_key": "scheduleWedThuTopic",
                "focus": "Nuanced pronunciation, idioms, and fluent public speaking.",
                "duration": "20 mins / day",
                "is_active_today": today_weekday in [2, 3]
            },
            {
                "days": "Friday - Saturday",
                "days_key": "scheduleFriSat",
                "topic": f"Composition, Written Expression & Grammar Mastery",
                "topic_key": "scheduleFriTopic",
                "focus": "Draft paragraphs, essays, and digital communication.",
                "duration": "25 mins / day",
                "is_active_today": today_weekday in [4, 5]
            },
            {
                "days": "Sunday",
                "days_key": "scheduleSun",
                "topic": "Fluency Certification & Mastery Quiz",
                "topic_key": "scheduleSunTopic",
                "focus": "Comprehensive competency exam and advanced badge certification.",
                "duration": "30 mins",
                "is_active_today": today_weekday == 6
            }
        ]

    progress_summary = {
        "completed_lessons_count": completed_count,
        "total_lessons_count": total_lessons,
        "completion_percentage": completion_pct,
        "total_xp_earned": user.xp,
        "current_streak_days": user.streak_days,
        "assigned_level": level,
        "learning_language": language,
        "weakest_skill": weakest_skill
    }

    next_lesson_info = {
        "id": next_lesson.id,
        "title": next_lesson.title,
        "description": next_lesson.description,
        "category": next_lesson.category,
        "level": next_lesson.level,
        "xp_reward": next_lesson.xp_reward,
        "order_index": next_lesson.order_index
    } if next_lesson else None

    return targets, schedule, progress_summary, next_lesson_info


@router.get("", response_model=LearningPathOut)
def get_learning_path(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """
    Returns a fully personalized, dynamic Learning Journey tailored to the user's
    selected language, assigned level, diagnostic assessment results, and completion progress.
    """
    user_lang = current_user.learning_language or "English"
    user_level = current_user.current_level or "Beginner"

    # Fetch user completion records
    user_completed_lessons = db.query(UserLesson).filter(
        UserLesson.user_id == current_user.id, 
        UserLesson.status == "completed"
    ).all()
    user_completed_ids = set(ul.lesson_id for ul in user_completed_lessons)

    # Fetch assessment and activity history
    latest_assessment = (
        db.query(Assessment)
        .filter(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.desc())
        .first()
    )
    voice_records = db.query(VoiceRecording).filter(VoiceRecording.user_id == current_user.id).all()
    quiz_attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == current_user.id).all()
    lesson_attempts = db.query(LessonAttempt).filter(LessonAttempt.user_id == current_user.id).all()

    # Query lessons matching active target language and user level
    level_lessons = db.query(Lesson).filter(
        Lesson.target_language == user_lang,
        Lesson.level.ilike(f"%{user_level}%")
    ).order_by(Lesson.order_index).all()

    if not level_lessons:
        level_lessons = db.query(Lesson).filter(
            Lesson.target_language == user_lang
        ).order_by(Lesson.order_index).all()

    if not level_lessons:
        level_lessons = db.query(Lesson).filter(
            Lesson.target_language == "English"
        ).order_by(Lesson.order_index).all()

    all_lessons = level_lessons

    # Retrieve or generate/update LearningPath record in DB
    path = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    rec = recommendation_service.generate_recommendations(user_level, user_lang)

    if not path:
        path = LearningPath(
            user_id=current_user.id,
            target_language=user_lang,
            assigned_level=user_level,
            modules=rec["path_structure"]
        )
        db.add(path)
        db.commit()
        db.refresh(path)
    elif path.target_language != user_lang or path.assigned_level != user_level:
        # Sync path language/level when user changes language
        path.target_language = user_lang
        path.assigned_level = user_level
        path.modules = rec["path_structure"]
        db.commit()
        db.refresh(path)

    # Attach live lessons to modules with real completion statuses
    enriched_modules = []
    current_mod_index = 0
    found_active_mod = False

    for idx, mod in enumerate(path.modules or []):
        cat = mod.get("category", "")
        cat_lessons = [l for l in all_lessons if l.category.lower() == cat.lower()]
        
        # If no specific category match, assign corresponding slice of lessons
        if not cat_lessons and all_lessons:
            start_i = idx % len(all_lessons)
            cat_lessons = [all_lessons[start_i]]

        lesson_list = []
        mod_has_uncompleted = False
        for l in cat_lessons:
            is_comp = l.id in user_completed_ids
            if not is_comp:
                mod_has_uncompleted = True
            lesson_list.append({
                "id": l.id,
                "title": l.title,
                "description": l.description,
                "category": l.category,
                "level": l.level,
                "xp_reward": l.xp_reward,
                "order_index": l.order_index,
                "is_completed": is_comp
            })

        if mod_has_uncompleted and not found_active_mod:
            current_mod_index = idx
            found_active_mod = True

        enriched_modules.append({
            "title": mod.get("title", f"{cat} Module"),
            "category": cat,
            "description": mod.get("description", ""),
            "lessons": lesson_list
        })

    # Update path's active module index
    path.current_module_index = current_mod_index
    try:
        db.commit()
    except Exception:
        db.rollback()

    # Generate dynamic targets, schedule, and progress summary
    targets, schedule, progress_summary, next_lesson_info = generate_personalized_targets_and_schedule(
        user=current_user,
        language=user_lang,
        level=user_level,
        all_lessons=all_lessons,
        completed_lesson_ids=user_completed_ids,
        assessment=latest_assessment,
        voice_records=voice_records,
        quiz_attempts=quiz_attempts,
        lesson_attempts=lesson_attempts
    )

    return {
        "id": path.id,
        "user_id": path.user_id,
        "target_language": path.target_language,
        "assigned_level": path.assigned_level,
        "modules": enriched_modules,
        "current_module_index": path.current_module_index,
        "today_study_targets": targets,
        "recommended_study_schedule": schedule,
        "progress_summary": progress_summary,
        "next_recommended_lesson": next_lesson_info
    }
