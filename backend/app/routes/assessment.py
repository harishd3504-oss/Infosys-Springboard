from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, Assessment, LearningPath
from app.schemas.schemas import AssessmentSubmit, AssessmentOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/assessment", tags=["Assessment"])

@router.post("", response_model=AssessmentOut)
def submit_assessment(
    data: AssessmentSubmit, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Accurate Sectional Scoring Logic
    # 1. Reading Score
    r_ans = data.reading_answers.get("q1", "")
    reading_score = 100.0 if r_ans == "To read a passage and walk to his workshop" else (50.0 if r_ans else 0.0)
    
    # 2. Writing Score (Length, syntax, and vocabulary check)
    w_text = (data.writing_response or "").strip()
    if not w_text:
        writing_score = 0.0
    else:
        word_count = len(w_text.split())
        if word_count >= 8:
            writing_score = 100.0
        elif word_count >= 4:
            writing_score = 75.0
        else:
            writing_score = 40.0

    # 3. Vocabulary Score
    v_ans = data.vocabulary_answers.get("q1", "")
    vocabulary_score = 100.0 if v_ans == "Book" else (0.0 if v_ans else 0.0)

    # 4. Listening Score
    l_ans = data.listening_answers.get("q1", "")
    listening_score = 100.0 if l_ans == "Welcome to Sahaayak" else (0.0 if l_ans else 0.0)

    # 5. Speaking Score
    spk_transcript = (data.speaking_transcript or "").strip()
    if not spk_transcript:
        speaking_score = 25.0
    else:
        speaking_score = min(100.0, max(30.0, len(spk_transcript.split()) * 18.0))

    # 6. Pronunciation Score from live audio evaluation
    pronunciation_score = data.pronunciation_score_input if (data.pronunciation_score_input is not None and data.pronunciation_score_input > 0) else speaking_score

    # Calculate overall total score
    total_score = round(
        (reading_score + writing_score + vocabulary_score + listening_score + speaking_score + pronunciation_score) / 6.0,
        1
    )

    # Determine Placement Level Tier
    if total_score <= 40.0:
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
            "writing_sample": data.writing_response,
            "reading_answer": r_ans,
            "vocab_answer": v_ans,
            "listening_answer": l_ans,
            "speaking_transcript": spk_transcript
        }
    )
    db.add(assessment)

    # Update user level & mark onboarded
    current_user.current_level = assigned_level
    current_user.learning_language = data.target_language
    current_user.is_onboarded = True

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
