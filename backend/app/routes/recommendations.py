from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User
from app.schemas.schemas import RecommendationOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

@router.get("", response_model=RecommendationOut)
def get_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rec = recommendation_service.generate_recommendations(
        level=current_user.current_level or "Beginner",
        target_language=current_user.learning_language or "English"
    )

    recommended_lessons = [
        {
            "id": 1,
            "title": f"Essentials of {mod['category']}",
            "category": mod["category"],
            "reason": f"Recommended for your level ({current_user.current_level or 'Beginner'}) to build {mod['category'].lower()} fluency."
        }
        for mod in rec["path_structure"][:3]
    ]

    return {
        "recommended_lessons": recommended_lessons,
        "focus_areas": rec["focus_areas"],
        "adaptive_notes": rec["adaptive_notes"]
    }
