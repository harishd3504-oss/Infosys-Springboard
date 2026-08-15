import os
import secrets
from datetime import datetime, timedelta

from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
import models

# ── Security Configuration ──────────────────────────────────────────────────
# JWT secret MUST be set via environment variable in production.
# A random fallback is generated per-process for development convenience,
# but a loud warning is printed so it is never accidentally used in production.
_env_secret = os.getenv("JWT_SECRET_KEY") or os.getenv("JWT_SECRET")
if _env_secret:
    SECRET_KEY = _env_secret
else:
    SECRET_KEY = secrets.token_urlsafe(64)
    print(
        "\n⚠️  WARNING: JWT_SECRET_KEY not set in environment. "
        "Using a random secret – tokens will be invalidated on restart. "
        "Set JWT_SECRET_KEY in your .env for production!\n"
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours (was 7 days)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# ── Password Hashing (bcrypt via passlib) ────────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hashes a password using bcrypt with an automatically generated salt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against the bcrypt hash.
    
    Also handles legacy PBKDF2 hashes (hex strings) for backward compatibility
    with existing accounts created before the bcrypt migration.
    """
    # Legacy check: old PBKDF2-SHA256 hashes are 64-char hex strings
    if len(hashed_password) == 64 and all(c in '0123456789abcdef' for c in hashed_password):
        import hashlib
        legacy_salt = "bhashavibe_salt_2026"
        legacy_hash = hashlib.pbkdf2_hmac(
            'sha256',
            plain_password.encode('utf-8'),
            legacy_salt.encode('utf-8'),
            100000
        ).hex()
        return legacy_hash == hashed_password
    # Modern bcrypt verification
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    """Generates a signed JWT access token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> models.User:
    """Dependency to retrieve current authenticated user from JWT Token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials or token expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user
