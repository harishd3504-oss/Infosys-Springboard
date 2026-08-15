from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.database import get_db
from app.models.models import User, ProgressReport
from app.schemas.schemas import UserRegister, UserLogin, Token, UserOut, UserUpdateLanguage, MarkOnboarded
from app.auth import get_password_hash, verify_password, create_access_token
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register")
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    # Check if user with email already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    # Hash password and create user
    hashed_pwd = get_password_hash(user_data.password)
    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_pwd,
        native_language=user_data.native_language,
        role="Learner",
        current_level="Beginner",
        is_onboarded=False,
        xp=0,
        streak_days=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Initialize empty progress report
    progress = ProgressReport(user_id=new_user.id)
    db.add(progress)
    db.commit()

    # Generate JWT token
    token = create_access_token({"sub": str(new_user.id), "role": new_user.role})
    
    return {
        "token": token,
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "full_name": new_user.full_name,
            "email": new_user.email,
            "native_language": new_user.native_language,
            "learning_language": new_user.learning_language,
            "role": new_user.role,
            "current_level": new_user.current_level,
            "is_onboarded": new_user.is_onboarded,
            "xp": new_user.xp,
            "streak_days": new_user.streak_days
        }
    }

@router.post("/login")
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return {
        "token": token,
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "native_language": user.native_language,
            "learning_language": user.learning_language,
            "role": user.role,
            "current_level": user.current_level,
            "is_onboarded": user.is_onboarded,
            "xp": user.xp,
            "streak_days": user.streak_days
        }
    }

@router.get("/me", response_model=UserOut)
@router.get("/profile", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/update-language")
def update_learning_language(
    data: UserUpdateLanguage, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    current_user.learning_language = data.learning_language
    db.commit()
    db.refresh(current_user)
    return {"message": "Learning language updated successfully", "learning_language": current_user.learning_language}

@router.post("/update-level")
def update_user_level(
    payload: Dict[str, Any] = Body(default={}),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    level = payload.get("level") or payload.get("current_level") or "Beginner"
    current_user.current_level = level
    db.commit()
    db.refresh(current_user)
    return {
        "message": "Level updated successfully",
        "current_level": current_user.current_level,
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "current_level": current_user.current_level,
            "learning_language": current_user.learning_language
        }
    }

@router.post("/mark-onboarded")
def mark_onboarded(
    payload: Dict[str, Any] = Body(default={}),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    current_user.is_onboarded = True
    if "level" in payload:
        current_user.current_level = payload["level"]
    db.commit()
    db.refresh(current_user)
    return {
        "message": "User onboarded successfully",
        "is_onboarded": True,
        "level": current_user.current_level,
        "current_level": current_user.current_level
    }
