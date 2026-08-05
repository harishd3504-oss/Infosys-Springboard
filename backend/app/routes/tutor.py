from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User
from app.schemas.schemas import TutorQuery, TutorResponse
from app.middleware.auth_middleware import get_current_user
from app.services.tutor_service import tutor_service

router = APIRouter(prefix="/tutor", tags=["AI Tutor"])

@router.post("/ask", response_model=TutorResponse)
def ask_ai_tutor(
    query_data: TutorQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    res = tutor_service.answer_query(
        query=query_data.query,
        language=current_user.learning_language or "English",
        native_language=current_user.native_language or "Hindi"
    )
    return res
