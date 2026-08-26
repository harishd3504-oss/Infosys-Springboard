"""
Recommendations Route.
Provides dynamic AI course recommendations via:
- GET /recommendations/{user_id}
- POST /recommendations
- GET /recommendations
"""
import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import User
from app.schemas.schemas import RecommendationResponse, RecommendationRequest, RecommendationOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import (
    recommendation_service, 
    calculate_user_level, 
    build_golden_recommendation_prompt
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("/{user_id}", response_model=RecommendationResponse)
def get_user_recommendations(
    user_id: int,
    ai_service: Optional[str] = Query(None, description="AI Provider: groq, gemini, openai, mock"),
    language: Optional[str] = Query(None, description="Target learning language"),
    db: Session = Depends(get_db)
):
    """
    Retrieve personalized course recommendations for a specific user ID.
    Connects to database, evaluates assessment scores, determines user level,
    builds the golden prompt, queries the AI provider, and returns validated JSON.
    """
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found."
            )

        recommendations = recommendation_service.generate_ai_recommendations(
            db=db,
            user_id=user_id,
            ai_service=ai_service,
            target_language=language or user.learning_language
        )
        return recommendations
    except HTTPException:
        raise
    except ValueError as ve:
        logger.warning(f"Recommendation validation error: {str(ve)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(ve)
        )
    except Exception as e:
        logger.error(f"Error processing recommendations for user_id={user_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate recommendations. Please try again."
        )


@router.post("", response_model=RecommendationResponse)
def post_user_recommendations(
    payload: RecommendationRequest,
    db: Session = Depends(get_db)
):
    """
    Generate recommendations via POST request with custom parameters.
    """
    if not payload.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user_id is required in request payload."
        )

    try:
        user_id_int = int(payload.user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user_id must be a valid integer."
        )

    user = db.query(User).filter(User.id == user_id_int).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id_int} not found."
        )

    try:
        recommendations = recommendation_service.generate_ai_recommendations(
            db=db,
            user_id=user_id_int,
            ai_service=payload.ai_service,
            target_language=payload.language or user.learning_language,
            thresholds=payload.thresholds
        )
        return recommendations
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in POST recommendations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal recommendation engine error."
        )


@router.get("", response_model=RecommendationResponse)
def get_current_user_recommendations(
    user_id: Optional[int] = Query(None),
    ai_service: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieve recommendations for the currently authenticated user (or specified user_id).
    """
    target_user_id = user_id or current_user.id
    user = db.query(User).filter(User.id == target_user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {target_user_id} not found."
        )

    try:
        recommendations = recommendation_service.generate_ai_recommendations(
            db=db,
            user_id=target_user_id,
            ai_service=ai_service,
            target_language=language or user.learning_language
        )
        return recommendations
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in GET recommendations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate recommendations."
        )
