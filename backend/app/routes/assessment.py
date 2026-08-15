from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from app.database import get_db
from app.models.models import User, Assessment, LearningPath, ProgressReport
from app.schemas.schemas import AssessmentSubmit, AssessmentOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import recommendation_service
from app.routes.notifications import create_notification

router = APIRouter(prefix="/assessment", tags=["Assessment"])

# Expected correct answers for standardized evaluation
READING_KEY = {
    "q1": ["To read and walk", "To read a passage and walk to his workshop"],
    "q2": ["6:00 AM", "6:00 am", "6 am"],
    "q3": ["Warm water", "warm water"],
    "q4": ["News passage", "news passage"],
    "q5": ["Community workshop", "community workshop"]
}

VOCABULARY_KEY = {
    "v1": ["Book", "book"],
    "v2": ["Breakfast", "breakfast"],
    "v3": ["Joyful", "joyful"],
    "v4": ["Cold", "cold"],
    "v5": ["School", "school"]
}

LISTENING_KEY = {
    "l1": ["Welcome to Sahaayak", "welcome to sahaayak"],
    "l2": ["Good morning, let us start our lesson.", "Good morning"],
    "l3": ["Books open doors to new worlds.", "Books open doors"],
    "l4": ["Knowledge is power.", "knowledge is power"],
    "l5": ["Learning everyday makes you confident.", "Learning everyday"]
}


@router.post("", response_model=AssessmentOut)
def submit_assessment(
    data: AssessmentSubmit, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # 1. Reading Score (5 questions, 20 pts each)
    r_correct = 0
    for q_id, valid_opts in READING_KEY.items():
        user_ans = str(data.reading_answers.get(q_id, "")).strip()
        if any(user_ans.lower() == opt.lower() for opt in valid_opts):
            r_correct += 1
        elif user_ans:  # partial credit for attempt
            r_correct += 0.5
    reading_score = round((r_correct / 5.0) * 100.0, 1)

    # 2. Writing Score (5 prompts, 20 pts each)
    w_points = 0.0
    writing_dict = data.writing_response if isinstance(data.writing_response, dict) else {"w1": str(data.writing_response)}
    for i in range(1, 6):
        w_text = str(writing_dict.get(f"w{i}", "")).strip()
        if not w_text:
            continue
        words = len(w_text.split())
        if words >= 4:
            w_points += 20.0
        elif words >= 2:
            w_points += 15.0
        elif words >= 1:
            w_points += 10.0
    writing_score = round(min(100.0, max(20.0 if any(writing_dict.values()) else 0.0, w_points)), 1)

    # 3. Vocabulary Score (5 questions, 20 pts each)
    v_correct = 0
    for v_id, valid_opts in VOCABULARY_KEY.items():
        user_ans = str(data.vocabulary_answers.get(v_id, "")).strip()
        if any(user_ans.lower() == opt.lower() for opt in valid_opts):
            v_correct += 1
        elif user_ans:
            v_correct += 0.5
    vocabulary_score = round((v_correct / 5.0) * 100.0, 1)

    # 4. Listening Score (5 questions, 20 pts each)
    l_correct = 0
    for l_id, valid_opts in LISTENING_KEY.items():
        user_ans = str(data.listening_answers.get(l_id, "")).strip()
        if any(user_ans.lower() == opt.lower() for opt in valid_opts):
            l_correct += 1
        elif user_ans:
            l_correct += 0.5
    listening_score = round((l_correct / 5.0) * 100.0, 1)

    # 5. Speaking Score
    spk_transcript = (data.speaking_transcript or "").strip()
    if spk_transcript:
        spk_words = len(spk_transcript.split())
        speaking_score = round(min(100.0, max(40.0, spk_words * 18.0)), 1)
    else:
        speaking_score = 50.0

    # 6. Pronunciation Score
    if data.pronunciation_score_input is not None and data.pronunciation_score_input > 0:
        pronunciation_score = float(data.pronunciation_score_input)
    else:
        pronunciation_score = speaking_score

    # Calculate overall total score
    total_score = round(
        (reading_score + writing_score + vocabulary_score + listening_score + speaking_score + pronunciation_score) / 6.0,
        1
    )

    # Determine Placement Level Tier
    if total_score <= 45.0:
        assigned_level = "Beginner"
    elif total_score <= 75.0:
        assigned_level = "Intermediate"
    else:
        assigned_level = "Advanced"

    # Save Assessment record
    assessment = Assessment(
        user_id=current_user.id,
        target_language=data.target_language,
        reading_score=reading_score,
        writing_score=writing_score,
        vocabulary_score=vocabulary_score,
        listening_score=listening_score,
        speaking_score=speaking_score,
        pronunciation_score=pronunciation_score,
        total_score=total_score,
        assigned_level=assigned_level,
        details={
            "writing_sample": writing_dict,
            "reading_answers": data.reading_answers,
            "vocab_answers": data.vocabulary_answers,
            "listening_answers": data.listening_answers,
            "speaking_transcript": spk_transcript
        }
    )
    db.add(assessment)

    # Update user level & mark onboarded
    current_user.current_level = assigned_level
    current_user.learning_language = data.target_language
    current_user.is_onboarded = True
    current_user.xp += 50  # Reward 50 XP for finishing initial diagnostic assessment

    # Update progress report
    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        progress.reading_proficiency = reading_score
        progress.writing_proficiency = writing_score
        progress.listening_proficiency = listening_score
        progress.speaking_proficiency = speaking_score
        progress.xp_earned += 50

    # Generate Learning Path
    rec = recommendation_service.generate_recommendations(assigned_level, data.target_language)
    learning_path = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    if not learning_path:
        learning_path = LearningPath(
            user_id=current_user.id,
            target_language=data.target_language,
            assigned_level=assigned_level,
            modules=rec["path_structure"]
        )
        db.add(learning_path)
    else:
        learning_path.assigned_level = assigned_level
        learning_path.target_language = data.target_language
        learning_path.modules = rec["path_structure"]

    # Send placement notification
    create_notification(
        db,
        user_id=current_user.id,
        type="assessment",
        title=f"Assessment Complete: {assigned_level} Level!",
        message=f"You scored {total_score}% overall and earned +50 XP. Your personalized learning modules are ready!",
        icon="🎯"
    )

    db.commit()
    db.refresh(assessment)

    return assessment


@router.get("", response_model=AssessmentOut)
def get_latest_assessment(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    assessment = db.query(Assessment).filter(Assessment.user_id == current_user.id).order_by(Assessment.created_at.desc()).first()
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No initial assessment found for user"
        )
    return assessment
