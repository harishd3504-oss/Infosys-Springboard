from fastapi import APIRouter, Depends, HTTPException, status, Body, Request, Response
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from app.database import get_db
from app.models.models import User, ProgressReport
from app.schemas.schemas import UserRegister, UserLogin, Token, UserOut, UserUpdateLanguage, MarkOnboarded
from app.auth import (
    get_password_hash, verify_password, create_access_token, 
    create_refresh_token, rotate_refresh_token, revoke_refresh_token,
    revoke_access_token
)
from app.middleware.auth_middleware import get_current_user
from app.config import settings
from pydantic import BaseModel

class TokenRefreshRequest(BaseModel):
    refresh_token: Optional[str] = None

class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None

router = APIRouter(prefix="/auth", tags=["Authentication"])

import re

def sanitize_input(text: Optional[str], max_len: int = 255) -> str:
    if not text:
        return ""
    cleaned = re.sub(r'<[^>]+>', '', text.strip())
    return cleaned[:max_len]

def set_refresh_cookie(response: Response, refresh_token: str):
    """Set HttpOnly, Secure, SameSite cookie for refresh token."""
    is_prod = settings.ENVIRONMENT.lower() == "production"
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=is_prod,
        samesite="strict" if is_prod else "lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
        path="/"
    )

def clear_refresh_cookie(response: Response):
    """Clear HttpOnly refresh token cookie on logout."""
    response.delete_cookie(key="refresh_token", path="/")
    response.delete_cookie(key="refresh_token", path="/api/auth")

@router.post("/register")
def register(user_data: UserRegister, response: Response, db: Session = Depends(get_db)):
    # Sanitize user inputs
    name = sanitize_input(user_data.full_name or user_data.fullName or "Learner", 100)
    email = sanitize_input(user_data.email.lower(), 255)
    native_lang = sanitize_input(user_data.native_language or "Hindi", 50)
    learning_lang = sanitize_input(user_data.learning_language or "English", 50)

    # Check if user with email already exists
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    # Hash password and create user
    hashed_pwd = get_password_hash(user_data.password)
    new_user = User(
        full_name=name,
        email=email,
        hashed_password=hashed_pwd,
        native_language=native_lang,
        learning_language=learning_lang,
        role="Learner",
        current_level="Beginner",
        is_onboarded=False,
        xp=0,
        streak_days=0
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Initialize empty progress report
    progress = ProgressReport(user_id=new_user.id)
    db.add(progress)
    db.commit()

    # Generate JWT access token (15 mins) and rotating refresh token (7 days)
    access_token = create_access_token({"sub": str(new_user.id), "role": new_user.role, "email": new_user.email})
    refresh_token = create_refresh_token(db, new_user.id)
    
    # Store refresh token in HttpOnly Cookie
    set_refresh_cookie(response, refresh_token)
    
    return {
        "token": access_token,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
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
def login(login_data: UserLogin, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Generate short-lived access token (15 mins) and cryptographic refresh token (7 days)
    access_token = create_access_token({"sub": str(user.id), "role": user.role, "email": user.email})
    refresh_token = create_refresh_token(db, user.id)

    # Store refresh token in HttpOnly Cookie
    set_refresh_cookie(response, refresh_token)

    return {
        "token": access_token,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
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

@router.post("/refresh")
def refresh_token(
    request: Request,
    response: Response,
    payload: Optional[TokenRefreshRequest] = None,
    db: Session = Depends(get_db)
):
    """Perform refresh token rotation: accepts token from HttpOnly cookie or request body."""
    token_str = None
    if payload and payload.refresh_token:
        token_str = payload.refresh_token
    elif request.cookies.get("refresh_token"):
        token_str = request.cookies.get("refresh_token")

    if not token_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token in cookie or request body."
        )

    new_access, new_refresh, user = rotate_refresh_token(db, token_str)
    set_refresh_cookie(response, new_refresh)

    return {
        "token": new_access,
        "access_token": new_access,
        "refresh_token": new_refresh,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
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

@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    payload: Optional[LogoutRequest] = None, 
    db: Session = Depends(get_db)
):
    """Revoke both access token (via JTI denylist) and refresh token upon logout, clearing HttpOnly cookies."""
    auth_header = request.headers.get("authorization")
    if auth_header and auth_header.startswith("Bearer "):
        access_token = auth_header.split(" ", 1)[1].strip()
        revoke_access_token(db, access_token)

    token_to_revoke = None
    if payload and payload.refresh_token:
        token_to_revoke = payload.refresh_token
    elif request.cookies.get("refresh_token"):
        token_to_revoke = request.cookies.get("refresh_token")

    if token_to_revoke:
        revoke_refresh_token(db, token_to_revoke)

    clear_refresh_cookie(response)
        
    return {"message": "Successfully logged out and revoked tokens"}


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

import os
import time
import uuid
from typing import Optional
from fastapi import File, UploadFile

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/svg+xml": ".svg"
}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

@router.post("/upload-photo")
@router.post("/profile-photo")
async def upload_profile_photo(
    file: Optional[UploadFile] = File(None),
    payload: Dict[str, Any] = Body(default={}),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload and update user profile avatar in any common image format (JPG, PNG, WEBP, GIF, SVG)."""
    photo_url = None

    if file:
        content_type = (file.content_type or "").lower()
        ext = os.path.splitext(file.filename or "")[1].lower()
        if content_type in ALLOWED_IMAGE_TYPES:
            ext = ALLOWED_IMAGE_TYPES[content_type]
        elif ext not in [".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image format. Allowed formats: JPG, JPEG, PNG, WEBP, GIF, SVG."
            )
        
        file_bytes = await file.read()
        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image file size exceeds maximum limit of 5MB."
            )

        upload_dir = os.path.join(os.getcwd(), "uploads", "avatars")
        os.makedirs(upload_dir, exist_ok=True)
        filename = f"avatar_{current_user.id}_{int(time.time())}_{uuid.uuid4().hex[:6]}{ext}"
        filepath = os.path.join(upload_dir, filename)
        with open(filepath, "wb") as f:
            f.write(file_bytes)
        photo_url = f"/uploads/avatars/{filename}"

    elif "photo_data" in payload or "photo" in payload:
        data_uri = payload.get("photo_data") or payload.get("photo")
        if not data_uri or not (data_uri.startswith("data:image/") or data_uri.startswith("http")):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image data provided."
            )
        photo_url = data_uri

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No photo file or data provided."
        )

    current_user.profile_picture = photo_url
    current_user.profile_photo = photo_url
    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile picture updated successfully",
        "profile_picture": photo_url,
        "profile_photo": photo_url,
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "profile_picture": photo_url,
            "profile_photo": photo_url,
            "current_level": current_user.current_level,
            "learning_language": current_user.learning_language,
            "native_language": current_user.native_language,
            "role": current_user.role,
            "is_onboarded": current_user.is_onboarded,
            "xp": current_user.xp,
            "streak_days": current_user.streak_days
        }
    }


# ── Two-Factor Authentication (2FA / MFA) Endpoints ─────────────────────────
from app.auth import generate_totp_secret, get_totp_uri, verify_totp_code

class TwoFactorVerifyRequest(BaseModel):
    code: str

@router.post("/2fa/setup")
def setup_two_factor(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate TOTP secret and setup URI for authenticator apps (Google Authenticator, Authy, etc.).
    """
    secret = generate_totp_secret()
    current_user.two_factor_secret = secret
    db.commit()

    otpauth_url = get_totp_uri(secret, current_user.email, "Sahaayak AI")
    return {
        "secret": secret,
        "otpauth_url": otpauth_url,
        "message": "Scan the QR code or enter this secret in your authenticator app."
    }

@router.post("/2fa/enable")
def enable_two_factor(
    payload: TwoFactorVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Verify the 6-digit TOTP code and enable Two-Factor Authentication.
    """
    if not current_user.two_factor_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA has not been initiated. Please run setup first."
        )

    is_valid = verify_totp_code(current_user.two_factor_secret, payload.code)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid 6-digit authentication code. Please check your authenticator app."
        )

    current_user.is_two_factor_enabled = True
    db.commit()

    return {
        "status": "success",
        "message": "Two-Factor Authentication has been successfully enabled."
    }

@router.post("/2fa/disable")
def disable_two_factor(
    payload: TwoFactorVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Disable Two-Factor Authentication with code verification.
    """
    if not current_user.is_two_factor_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is not enabled on this account."
        )

    is_valid = verify_totp_code(current_user.two_factor_secret, payload.code)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid authentication code."
        )

    current_user.is_two_factor_enabled = False
    current_user.two_factor_secret = None
    db.commit()

    return {
        "status": "success",
        "message": "Two-Factor Authentication has been disabled."
    }

