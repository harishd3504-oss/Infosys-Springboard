from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import OfficialLearning, User
from app.schemas.schemas import OfficialLearningOut
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/official-learning", tags=["Official Learning"])

@router.get("", response_model=List[OfficialLearningOut])
def get_official_resources(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    language: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve curated official learning guides, tutorials, and tips."""
    query = db.query(OfficialLearning)
    
    target_lang = language or current_user.learning_language or "English"
    query = query.filter(OfficialLearning.language == target_lang)
    
    if category:
        query = query.filter(OfficialLearning.category.ilike(f"%{category}%"))
    if difficulty:
        query = query.filter(OfficialLearning.difficulty.ilike(f"%{difficulty}%"))
        
    return query.all()

@router.get("/{resource_id}", response_model=OfficialLearningOut)
def get_resource_detail(
    resource_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    resource = db.query(OfficialLearning).filter(OfficialLearning.id == resource_id).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    return resource
