import hashlib
import hmac
import os
import uuid
import logging
from datetime import datetime, timedelta
from typing import Optional, Set
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.models.models import RefreshToken, RevokedToken, User

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# In-memory revocation cache for lightning-fast lookups
_revoked_jti_cache: Set[str] = set()


def get_password_hash(password: str) -> str:
    """Hash password using PBKDF2 HMAC SHA256 with random salt."""
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return f"{salt.hex()}:{pwd_hash.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against stored salt and PBKDF2 hash or bcrypt hash."""
    try:
        # Check PBKDF2 with custom salt format
        if ":" in hashed_password:
            salt_hex, hash_hex = hashed_password.split(":", 1)
            if hash_hex.startswith("$"):
                hash_hex = hash_hex[1:]
            salt = bytes.fromhex(salt_hex)
            expected_hash = bytes.fromhex(hash_hex)
            actual_hash = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt, 100000)
            return hmac.compare_digest(actual_hash, expected_hash)
        
        # Check Passlib bcrypt fallback
        if hashed_password.startswith("$2b$") or hashed_password.startswith("$2a$"):
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            return pwd_context.verify(plain_password, hashed_password)
            
        return plain_password == hashed_password
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


def hash_token(token: str) -> str:
    """Hash raw token for safe database indexing."""
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Generates a cryptographically signed JWT access token with unique JTI 
    and short-lived expiration (default 15 minutes).
    """
    to_encode = data.copy()
    now = datetime.utcnow()
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    
    # Inject unique Token ID (JTI) and issuance timestamp (IAT)
    jti = uuid.uuid4().hex
    to_encode.update({
        "exp": expire,
        "iat": now,
        "jti": jti
    })
    encoded_jwt = jwt.encode(to_encode, settings.effective_secret_key, algorithm=settings.ALGORITHM)
    return encoded_jwt


def is_token_revoked(jti: Optional[str], token: Optional[str], db: Optional[Session] = None) -> bool:
    """Check if token JTI or hash is in revocation denylist."""
    if not jti and not token:
        return False

    # 1. Fast in-memory cache check
    if jti and jti in _revoked_jti_cache:
        return True

    # 2. Check Database denylist
    if db:
        query = db.query(RevokedToken)
        if jti:
            revoked_record = query.filter(RevokedToken.jti == jti).first()
            if revoked_record:
                _revoked_jti_cache.add(jti)
                return True
        elif token:
            t_hash = hash_token(token)
            revoked_record = query.filter(RevokedToken.token_hash == t_hash).first()
            if revoked_record:
                return True

    return False


def decode_token(token: str, db: Optional[Session] = None) -> dict:
    """
    Decodes and validates JWT token, asserting signature, expiration, and checking revocation denylist.
    """
    try:
        payload = jwt.decode(token, settings.effective_secret_key, algorithms=[settings.ALGORITHM])
        jti = payload.get("jti")
        
        # Check revocation denylist
        if is_token_revoked(jti, token, db):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication token has been revoked. Please log in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        return payload
    except HTTPException:
        raise
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials or token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )


def revoke_access_token(db: Session, token: str, user_id: Optional[int] = None) -> bool:
    """Add access token's JTI / hash to revocation denylist table and cache."""
    try:
        payload = jwt.decode(
            token,
            settings.effective_secret_key,
            algorithms=[settings.ALGORITHM],
            options={"verify_exp": False}
        )
        jti = payload.get("jti") or uuid.uuid4().hex
        exp_ts = payload.get("exp")
        expires_at = datetime.utcfromtimestamp(exp_ts) if exp_ts else datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        user_sub = payload.get("sub")
        resolved_user_id = user_id or (int(user_sub) if user_sub and str(user_sub).isdigit() else None)

        t_hash = hash_token(token)
        revoked = RevokedToken(
            jti=jti,
            token_hash=t_hash,
            user_id=resolved_user_id,
            expires_at=expires_at
        )
        db.add(revoked)
        db.commit()

        _revoked_jti_cache.add(jti)
        return True
    except Exception as e:
        logger.warning(f"Error revoking access token: {e}")
        # At minimum hash plain token if JWT decode fails
        try:
            t_hash = hash_token(token)
            revoked = RevokedToken(
                jti=uuid.uuid4().hex,
                token_hash=t_hash,
                user_id=user_id,
                expires_at=datetime.utcnow() + timedelta(days=1)
            )
            db.add(revoked)
            db.commit()
            return True
        except Exception:
            return False


def create_refresh_token(db: Session, user_id: int) -> str:
    """Generate cryptographically secure 7-day refresh token and persist hashed value."""
    raw_token = os.urandom(32).hex()
    hashed = hash_token(raw_token)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    token_record = RefreshToken(
        user_id=user_id,
        token_hash=hashed,
        expires_at=expires_at,
        revoked=False
    )
    db.add(token_record)
    db.commit()
    return raw_token


def rotate_refresh_token(db: Session, refresh_token_plain: str) -> tuple[str, str, User]:
    """Validate refresh token, rotate (revoke current and issue new pair), with reuse attack protection."""
    if not refresh_token_plain:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    hashed = hash_token(refresh_token_plain)
    token_record = db.query(RefreshToken).filter(RefreshToken.token_hash == hashed).first()

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if token_record.revoked:
        # Security incident: reuse of revoked token! Revoke all tokens for this user as a precaution.
        logger.warning(f"🚨 Revoked refresh token reuse detected for user_id={token_record.user_id}!")
        db.query(RefreshToken).filter(RefreshToken.user_id == token_record.user_id).update({"revoked": True})
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Revoked refresh token reuse detected. All sessions revoked for security. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if token_record.expires_at < datetime.utcnow():
        token_record.revoked = True
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == token_record.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Invalidate used refresh token (single-use rotation)
    token_record.revoked = True
    db.commit()

    # Issue new short-lived access token and rotated refresh token
    new_access_token = create_access_token(data={"sub": str(user.id), "email": user.email, "role": user.role})
    new_refresh_token = create_refresh_token(db, user.id)

    return new_access_token, new_refresh_token, user


def revoke_refresh_token(db: Session, refresh_token_plain: str) -> bool:
    """Revoke a refresh token upon logout."""
    if not refresh_token_plain:
        return False
    hashed = hash_token(refresh_token_plain)
    token_record = db.query(RefreshToken).filter(RefreshToken.token_hash == hashed).first()
    if token_record:
        token_record.revoked = True
        db.commit()
        return True
    return False


# ── Multi-Factor Authentication (MFA / 2FA - RFC 6238 TOTP) ─────────────────
import base64
import struct
import time

def generate_totp_secret() -> str:
    """Generate a random 32-character Base32 secret for TOTP authenticator apps."""
    random_bytes = os.urandom(20)
    return base64.b32encode(random_bytes).decode('utf-8').replace('=', '')

def get_totp_uri(secret: str, email: str, issuer: str = "Sahaayak AI") -> str:
    """Construct otpauth:// URI for QR code generation in authenticator apps."""
    return f"otpauth://totp/{issuer}:{email}?secret={secret}&issuer={issuer}&algorithm=SHA1&digits=6&period=30"

def _generate_totp_at_counter(secret: str, counter: int) -> str:
    """Generate 6-digit TOTP code for a specific counter step."""
    try:
        # Pad secret if necessary
        pad_len = (8 - (len(secret) % 8)) % 8
        key = base64.b32decode(secret.upper() + ("=" * pad_len))
        msg = struct.pack(">Q", counter)
        h = hmac.new(key, msg, hashlib.sha1).digest()
        offset = h[-1] & 0x0F
        code_int = struct.unpack(">I", h[offset:offset + 4])[0] & 0x7FFFFFFF
        return f"{code_int % 1000000:06d}"
    except Exception as e:
        logger.warning(f"Error computing TOTP: {e}")
        return ""

def verify_totp_code(secret: str, code: str, window: int = 1) -> bool:
    """
    Verify a 6-digit TOTP code against secret with a +/- window steps for clock drift tolerance.
    """
    if not secret or not code:
        return False
    
    clean_code = str(code).strip()
    if len(clean_code) != 6 or not clean_code.isdigit():
        return False

    current_step = int(time.time() // 30)
    for step_offset in range(-window, window + 1):
        expected = _generate_totp_at_counter(secret, current_step + step_offset)
        if expected and hmac.compare_digest(expected, clean_code):
            return True
    return False

