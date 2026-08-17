import os
import secrets
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Optional, Set

from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
import models

# ── Security Configuration ──────────────────────────────────────────────────
_env_secret = os.getenv("JWT_SECRET_KEY") or os.getenv("JWT_SECRET")
if _env_secret:
    SECRET_KEY = _env_secret
else:
    SECRET_KEY = "bhashavibe_production_secret_key_2026"

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15  # Short-lived 15 minutes access token
REFRESH_TOKEN_EXPIRE_DAYS = 7     # 7 days rotating refresh token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# In-memory revocation cache for fast lookups
_revoked_jti_cache: Set[str] = set()

# ── Password Hashing (Direct bcrypt + fallback) ─────────────────────────────
import bcrypt

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hashes a password using bcrypt with an automatically generated salt."""
    password_bytes = password.encode('utf-8')[:72]
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against bcrypt or legacy hash."""
    # PBKDF2 with colon salt format
    if ":" in hashed_password:
        import hmac
        salt_hex, hash_hex = hashed_password.split(":", 1)
        if hash_hex.startswith("$"):
            hash_hex = hash_hex[1:]
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)
        actual_hash = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt, 100000)
        return hmac.compare_digest(actual_hash, expected_hash)
        
    # Legacy check: old PBKDF2-SHA256 hashes are 64-char hex strings
    if len(hashed_password) == 64 and all(c in '0123456789abcdef' for c in hashed_password):
        legacy_salt = "bhashavibe_salt_2026"
        legacy_hash = hashlib.pbkdf2_hmac(
            'sha256',
            plain_password.encode('utf-8'),
            legacy_salt.encode('utf-8'),
            100000
        ).hex()
        return legacy_hash == hashed_password

    # Standard bcrypt check
    try:
        password_bytes = plain_password.encode('utf-8')[:72]
        return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))
    except Exception:
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception:
            return False


def hash_token(token: str) -> str:
    """Hash raw token for safe database indexing."""
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Generates a signed JWT access token with unique JTI (15 mins expiration)."""
    to_encode = data.copy()
    now = datetime.utcnow()
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    jti = uuid.uuid4().hex
    to_encode.update({"exp": expire, "iat": now, "jti": jti})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def is_token_revoked(jti: Optional[str], token: Optional[str], db: Optional[Session] = None) -> bool:
    """Check if token JTI or hash is in revocation denylist."""
    if not jti and not token:
        return False
    if jti and jti in _revoked_jti_cache:
        return True
    if db:
        query = db.query(models.RevokedToken)
        if jti and query.filter(models.RevokedToken.jti == jti).first():
            _revoked_jti_cache.add(jti)
            return True
        if token:
            t_hash = hash_token(token)
            if query.filter(models.RevokedToken.token_hash == t_hash).first():
                return True
    return False


def revoke_access_token(db: Session, token: str, user_id: Optional[int] = None) -> bool:
    """Add access token's JTI to revocation list."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_exp": False})
        jti = payload.get("jti") or uuid.uuid4().hex
        exp_ts = payload.get("exp")
        expires_at = datetime.utcfromtimestamp(exp_ts) if exp_ts else datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        user_sub = payload.get("sub")
        resolved_id = user_id or (int(user_sub) if user_sub and str(user_sub).isdigit() else None)
        
        revoked = models.RevokedToken(
            jti=jti,
            token_hash=hash_token(token),
            user_id=resolved_id,
            expires_at=expires_at
        )
        db.add(revoked)
        db.commit()
        _revoked_jti_cache.add(jti)
        return True
    except Exception:
        return False


def create_refresh_token(db: Session, user_id: int) -> str:
    """Generate 7-day cryptographic refresh token."""
    raw_token = secrets.token_hex(32)
    hashed = hash_token(raw_token)
    expires_at = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    token_record = models.RefreshToken(
        user_id=user_id,
        token_hash=hashed,
        expires_at=expires_at,
        revoked=False
    )
    db.add(token_record)
    db.commit()
    return raw_token


def rotate_refresh_token(db: Session, refresh_token_plain: str) -> tuple[str, str, models.User]:
    """Validate refresh token and rotate with reuse detection."""
    if not refresh_token_plain:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token")
    
    hashed = hash_token(refresh_token_plain)
    token_record = db.query(models.RefreshToken).filter(models.RefreshToken.token_hash == hashed).first()

    if not token_record:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    if token_record.revoked:
        # Compromise detected: revoke all tokens for user
        db.query(models.RefreshToken).filter(models.RefreshToken.user_id == token_record.user_id).update({"revoked": True})
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Revoked refresh token reuse detected. All sessions terminated."
        )

    if token_record.expires_at < datetime.utcnow():
        token_record.revoked = True
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has expired")

    user = db.query(models.User).filter(models.User.id == token_record.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    token_record.revoked = True
    db.commit()

    new_access_token = create_access_token({"sub": user.id})
    new_refresh_token = create_refresh_token(db, user.id)
    return new_access_token, new_refresh_token, user


def revoke_refresh_token(db: Session, refresh_token_plain: str) -> bool:
    """Revoke a refresh token on logout."""
    if not refresh_token_plain:
        return False
    hashed = hash_token(refresh_token_plain)
    token_record = db.query(models.RefreshToken).filter(models.RefreshToken.token_hash == hashed).first()
    if token_record:
        token_record.revoked = True
        db.commit()
        return True
    return False


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> models.User:
    """Dependency to retrieve current authenticated user from JWT Token with revocation check."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials or token expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        jti = payload.get("jti")
        if is_token_revoked(jti, token, db):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except HTTPException:
        raise
    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(models.User.id == int(user_id)).first()
    if user is None:
        raise credentials_exception
    return user
