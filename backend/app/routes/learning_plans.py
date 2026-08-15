from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.models import LearningPlan, LearningPlanItem, User
from app.schemas.schemas import LearningPlanOut, LearningPlanItemCreate, LearningPlanItemUpdate
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/learning-plans", tags=["Learning Plans"])

@router.get("", response_model=LearningPlanOut)
@router.get("/plan", response_model=LearningPlanOut)
def get_user_learning_plan(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Fetch the current active learning plan with all items."""
    plan = db.query(LearningPlan).filter(
        LearningPlan.user_id == current_user.id,
        LearningPlan.status == "active"
    ).first()

    if not plan:
        # Create a default plan
        plan = LearningPlan(
            user_id=current_user.id,
            title=f"My Daily {current_user.learning_language or 'English'} Journey",
            daily_goal_minutes=15,
            status="active"
        )
        db.add(plan)
        db.commit()
        db.refresh(plan)

        # Seed default items
        default_items = [
            {"title": "Complete 1 Literacy Lesson", "category": "Lesson", "order_index": 1},
            {"title": "Practice 5 Pronunciation words", "category": "Speaking", "order_index": 2},
            {"title": "Take 1 Reading Comprehension quiz", "category": "Reading", "order_index": 3},
            {"title": "Review 5 Vocabulary cards", "category": "Vocabulary", "order_index": 4},
        ]
        for item_data in default_items:
            item = LearningPlanItem(
                plan_id=plan.id,
                title=item_data["title"],
                category=item_data["category"],
                order_index=item_data["order_index"],
                status="pending"
            )
            db.add(item)
        db.commit()

    items = db.query(LearningPlanItem).filter(
        LearningPlanItem.plan_id == plan.id
    ).order_by(LearningPlanItem.order_index).all()

    return {
        "id": plan.id,
        "title": plan.title,
        "daily_goal_minutes": plan.daily_goal_minutes,
        "status": plan.status,
        "items": [
            {
                "id": it.id,
                "title": it.title,
                "category": it.category,
                "lesson_id": it.lesson_id,
                "order_index": it.order_index,
                "status": it.status,
                "completed_at": it.completed_at.isoformat() if it.completed_at else None
            }
            for it in items
        ]
    }

@router.post("/items")
def add_plan_item(
    item_data: LearningPlanItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    plan = db.query(LearningPlan).filter(
        LearningPlan.user_id == current_user.id,
        LearningPlan.status == "active"
    ).first()

    if not plan:
        raise HTTPException(status_code=404, detail="Active plan not found")

    count = db.query(LearningPlanItem).filter(LearningPlanItem.plan_id == plan.id).count()

    new_item = LearningPlanItem(
        plan_id=plan.id,
        title=item_data.title,
        category=item_data.category,
        lesson_id=item_data.lesson_id,
        order_index=count + 1,
        status="pending"
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return {"message": "Item added successfully", "item_id": new_item.id}

@router.patch("/items/{item_id}")
def update_item_status(
    item_id: int,
    data: LearningPlanItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(LearningPlanItem).join(LearningPlan).filter(
        LearningPlanItem.id == item_id,
        LearningPlan.user_id == current_user.id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Plan item not found")

    item.status = data.status
    if data.status == "completed":
        item.completed_at = datetime.utcnow()
    else:
        item.completed_at = None

    db.commit()
    return {"message": "Plan item updated", "status": item.status}
