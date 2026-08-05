from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc
import models, schemas, auth

# User CRUD
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserRegister):
    hashed_pwd = auth.hash_password(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_pwd
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Create associated profile
    profile = models.UserProfile(
        user_id=db_user.id,
        full_name=user.full_name or "Learner",
        selected_language=user.selected_language or "Hindi",
        level_tier="Beginner",
        xp=0,
        streak_days=1
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    # Check and grant 'Welcome Learner' achievement if available
    first_badge = db.query(models.Achievement).filter(models.Achievement.code == "WELCOME").first()
    if first_badge:
        ua = models.UserAchievement(user_id=db_user.id, achievement_id=first_badge.id)
        db.add(ua)
        db.commit()

    return db_user

def get_user_profile(db: Session, user_id: int):
    return db.query(models.UserProfile).filter(models.UserProfile.user_id == user_id).first()

def update_user_profile(db: Session, user_id: int, update_data: schemas.ProfileUpdate):
    profile = get_user_profile(db, user_id)
    if not profile:
        return None
    if update_data.full_name is not None:
        profile.full_name = update_data.full_name
    if update_data.selected_language is not None:
        profile.selected_language = update_data.selected_language
    if update_data.avatar_emoji is not None:
        profile.avatar_emoji = update_data.avatar_emoji
    db.commit()
    db.refresh(profile)
    return profile

def add_user_xp(db: Session, user_id: int, points: int):
    profile = get_user_profile(db, user_id)
    if profile:
        profile.xp += points
        # Update level tier based on XP
        if profile.xp > 500:
            profile.level_tier = "Advanced"
        elif profile.xp > 150:
            profile.level_tier = "Intermediate"
        db.commit()
        db.refresh(profile)
    return profile

# Initial Assessment CRUD
def get_initial_assessments(db: Session, language: str):
    questions = db.query(models.InitialAssessment).filter(
        models.InitialAssessment.language == language
    ).all()
    if not questions:
        # Fallback to general/Hindi if specified language questions not found
        questions = db.query(models.InitialAssessment).all()[:5]
    return questions

def evaluate_initial_assessment(db: Session, user_id: int, submission: schemas.AssessmentSubmission):
    questions = get_initial_assessments(db, submission.language)
    correct = 0
    total = len(questions)

    for q in questions:
        user_ans = submission.answers.get(str(q.id)) or submission.answers.get(q.id)
        if user_ans and user_ans.strip().upper() == q.correct_answer.strip().upper():
            correct += 1

    percentage = (correct / total * 100.0) if total > 0 else 0.0
    
    if percentage >= 80:
        recommended_level = "Advanced"
    elif percentage >= 40:
        recommended_level = "Intermediate"
    else:
        recommended_level = "Beginner"

    # Update profile
    profile = get_user_profile(db, user_id)
    if profile:
        profile.level_tier = recommended_level
        profile.selected_language = submission.language
        profile.xp += int(percentage * 2) # Reward diagnostic completion
        db.commit()

    return schemas.AssessmentResult(
        score_percentage=percentage,
        recommended_level=recommended_level,
        correct_count=correct,
        total_count=total,
        message=f"Assessment complete! Your estimated proficiency for {submission.language} is {recommended_level}."
    )

# Lessons & Quizzes CRUD
def get_lessons_by_language(db: Session, user_id: int, language: str):
    lessons = db.query(models.Lesson).filter(models.Lesson.language == language).order_by(models.Lesson.order_index).all()
    
    # Check completed lessons
    completed_ids = set(
        r.lesson_id for r in db.query(models.UserProgress).filter(
            models.UserProgress.user_id == user_id,
            models.UserProgress.status == "completed"
        ).all()
    )

    result = []
    for l in lessons:
        quizzes = db.query(models.Quiz).filter(models.Quiz.lesson_id == l.id).all()
        quiz_list = [
            schemas.QuizResponse(
                id=q.id,
                quiz_type=q.quiz_type,
                prompt=q.prompt,
                option_a=q.option_a,
                option_b=q.option_b,
                option_c=q.option_c,
                option_d=q.option_d,
                audio_script=q.audio_script
            ) for q in quizzes
        ]
        
        result.append(schemas.LessonResponse(
            id=l.id,
            language=l.language,
            title=l.title,
            category=l.category,
            order_index=l.order_index,
            description=l.description or "",
            difficulty=l.difficulty,
            estimated_minutes=l.estimated_minutes,
            is_completed=(l.id in completed_ids),
            quizzes=quiz_list
        ))
    return result

def complete_lesson(db: Session, user_id: int, lesson_id: int, score: float):
    progress = db.query(models.UserProgress).filter(
        models.UserProgress.user_id == user_id,
        models.UserProgress.lesson_id == lesson_id
    ).first()

    if not progress:
        progress = models.UserProgress(
            user_id=user_id,
            lesson_id=lesson_id,
            status="completed",
            score=score
        )
        db.add(progress)
    else:
        progress.score = max(progress.score, score)
        progress.status = "completed"

    db.commit()

    # Reward XP
    earned_xp = int(score * 0.5) + 20
    add_user_xp(db, user_id, earned_xp)

    # Check for lesson milestone badges
    total_completed = db.query(models.UserProgress).filter(
        models.UserProgress.user_id == user_id,
        models.UserProgress.status == "completed"
    ).count()

    if total_completed >= 1:
        award_achievement_by_code(db, user_id, "FIRST_LESSON")
    if total_completed >= 5:
        award_achievement_by_code(db, user_id, "FIVE_LESSONS")

    return {"message": "Lesson progress saved!", "earned_xp": earned_xp}

# Speaking Records CRUD
def save_speaking_record(db: Session, user_id: int, analysis: schemas.SpeechAnalysisResponse, language: str):
    rec = models.SpeakingRecord(
        user_id=user_id,
        language=language,
        target_text=analysis.target_text,
        recognized_text=analysis.recognized_text,
        pronunciation_score=analysis.pronunciation_score,
        accent_score=analysis.accent_score,
        fluency_score=analysis.fluency_score,
        overall_score=analysis.overall_score,
        feedback=analysis.sarvam_ai_feedback
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    # Add XP for voice exercise
    earned_xp = int(analysis.overall_score * 0.4)
    add_user_xp(db, user_id, earned_xp)

    # Award voice master badge if score > 85
    if analysis.overall_score >= 85.0:
        award_achievement_by_code(db, user_id, "VOICE_MASTER")

    return rec

# Gamification CRUD
def get_leaderboard(db: Session):
    profiles = db.query(models.UserProfile).order_by(desc(models.UserProfile.xp)).limit(20).all()
    entries = []
    for idx, p in enumerate(profiles, start=1):
        user = db.query(models.User).filter(models.User.id == p.user_id).first()
        username = user.username if user else f"Learner_{p.user_id}"
        entries.append(schemas.LeaderboardEntry(
            rank=idx,
            username=username,
            avatar_emoji=p.avatar_emoji or "👤",
            selected_language=p.selected_language or "Hindi",
            level_tier=p.level_tier or "Beginner",
            xp=p.xp
        ))
    return entries

def get_user_achievements(db: Session, user_id: int):
    all_achievements = db.query(models.Achievement).all()
    unlocked_ids = set(
        ua.achievement_id for ua in db.query(models.UserAchievement).filter(
            models.UserAchievement.user_id == user_id
        ).all()
    )

    results = []
    for a in all_achievements:
        results.append(schemas.AchievementResponse(
            id=a.id,
            code=a.code,
            name=a.name,
            description=a.description,
            icon=a.icon,
            xp_reward=a.xp_reward,
            unlocked=(a.id in unlocked_ids)
        ))
    return results

def award_achievement_by_code(db: Session, user_id: int, code: str):
    achievement = db.query(models.Achievement).filter(models.Achievement.code == code).first()
    if not achievement:
        return
    existing = db.query(models.UserAchievement).filter(
        models.UserAchievement.user_id == user_id,
        models.UserAchievement.achievement_id == achievement.id
    ).first()
    if not existing:
        ua = models.UserAchievement(user_id=user_id, achievement_id=achievement.id)
        db.add(ua)
        add_user_xp(db, user_id, achievement.xp_reward)
        db.commit()
