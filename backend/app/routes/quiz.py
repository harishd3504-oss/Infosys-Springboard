from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, Quiz, QuizAttempt, ProgressReport
from app.schemas.schemas import QuizSubmit, QuizAttemptOut
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/quiz", tags=["Quizzes"])

@router.post("", response_model=QuizAttemptOut)
def submit_quiz_answer(
    data: QuizSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quiz = db.query(Quiz).filter(Quiz.id == data.quiz_id).first()
    if not quiz:
        # Fallback quiz evaluation if dynamically generated
        is_correct = True
        score = 100.0
    else:
        is_correct = (quiz.correct_answer.strip().lower() == data.user_answer.strip().lower())
        score = 100.0 if is_correct else 0.0

    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=data.quiz_id,
        user_answer=data.user_answer,
        is_correct=is_correct,
        score=score
    )
    db.add(attempt)

    if is_correct:
        current_user.xp += 10

    # Update progress report
    progress = db.query(ProgressReport).filter(ProgressReport.user_id == current_user.id).first()
    if progress:
        progress.quizzes_taken += 1
        # Recalculate average
        attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == current_user.id).all()
        if attempts:
            total_avg = sum(a.score for a in attempts) / len(attempts)
            progress.avg_quiz_score = round(total_avg, 1)

    db.commit()
    db.refresh(attempt)

    return attempt
