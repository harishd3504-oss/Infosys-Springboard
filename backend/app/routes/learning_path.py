from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, LearningPath, Lesson, UserLesson
from app.schemas.schemas import LearningPathOut
from app.middleware.auth_middleware import get_current_user
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/learning-path", tags=["Learning Path"])

@router.get("", response_model=LearningPathOut)
def get_learning_path(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    path = db.query(LearningPath).filter(LearningPath.user_id == current_user.id).first()
    if not path:
        # Generate default path if none exists yet
        rec = recommendation_service.generate_recommendations(
            current_user.current_level or "Beginner", 
            current_user.learning_language or "English"
        )
        path = LearningPath(
            user_id=current_user.id,
            target_language=current_user.learning_language or "English",
            assigned_level=current_user.current_level or "Beginner",
            modules=rec["path_structure"]
        )
        db.add(path)
        db.commit()
        db.refresh(path)

    # Attach lessons to modules
    all_lessons = db.query(Lesson).filter(Lesson.target_language == path.target_language).all()
    user_completed_ids = set(
        ul.lesson_id for ul in db.query(UserLesson).filter(
            UserLesson.user_id == current_user.id, 
            UserLesson.status == "completed"
        ).all()
    )

    enriched_modules = []
    for mod in path.modules:
        cat = mod.get("category", "")
        cat_lessons = [l for l in all_lessons if l.category.lower() == cat.lower()]
        lesson_list = []
        for l in cat_lessons:
            lesson_list.append({
                "id": l.id,
                "title": l.title,
                "description": l.description,
                "category": l.category,
                "level": l.level,
                "xp_reward": l.xp_reward,
                "is_completed": l.id in user_completed_ids
            })
        
        # If no DB lessons match category, add default lesson info
        if not lesson_list:
            lesson_list.append({
                "id": 100 + len(enriched_modules),
                "title": f"Essentials of {cat}",
                "description": f"Interactive lesson focusing on {cat.lower()} mastery.",
                "category": cat,
                "level": path.assigned_level,
                "xp_reward": 20,
                "is_completed": False
            })

        enriched_modules.append({
            "title": mod.get("title", f"{cat} Module"),
            "category": cat,
            "description": mod.get("description", ""),
            "lessons": lesson_list
        })

    return {
        "id": path.id,
        "user_id": path.user_id,
        "target_language": path.target_language,
        "assigned_level": path.assigned_level,
        "modules": enriched_modules,
        "current_module_index": path.current_module_index
    }
