"""
ResearchCode Nexus — Security & Authentication

- JWT token management (JOSE)
- Password hashing (bcrypt)
- API key middleware
- Role-based access control
"""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

# =============================================================================
# Password Hashing
# =============================================================================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


# =============================================================================
# JWT Tokens
# =============================================================================

ALGORITHM = "HS256"


class TokenPayload(BaseModel):
    """JWT token payload."""

    sub: str  # user ID or session ID
    exp: datetime
    iat: datetime
    type: Literal["access", "refresh", "session"] = Field(
        default="access",
        description="Token type",
    )
    scopes: list[str] = []


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
    scopes: list[str] | None = None,
) -> str:
    """Create a short-lived JWT access token."""
    if expires_delta is None:
        expires_delta = timedelta(minutes=30)

    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "exp": now + expires_delta,
        "iat": now,
        "type": "access",
        "scopes": scopes or [],
    }
    secret = settings.nextauth_secret or settings.session_secret or "dev-secret"
    return jwt.encode(payload, secret, algorithm=ALGORITHM)


def create_refresh_token(subject: str) -> str:
    """Create a longer-lived JWT refresh token."""
    now = datetime.now(timezone.utc)
    expires_delta = timedelta(days=7)
    payload = {
        "sub": subject,
        "exp": now + expires_delta,
        "iat": now,
        "type": "refresh",
        "scopes": [],
    }
    secret = settings.nextauth_secret or settings.session_secret or "dev-secret"
    return jwt.encode(payload, secret, algorithm=ALGORITHM)


def create_session_token(
    session_id: str,
    user_id: str,
    scopes: list[str] | None = None,
) -> str:
    """Create a session token for collaborative sessions."""
    now = datetime.now(timezone.utc)
    expires_delta = timedelta(hours=24)
    payload = {
        "sub": user_id,
        "session_id": session_id,
        "exp": now + expires_delta,
        "iat": now,
        "type": "session",
        "scopes": scopes or [],
    }
    secret = settings.nextauth_secret or settings.session_secret or "dev-secret"
    return jwt.encode(payload, secret, algorithm=ALGORITHM)


def decode_token(token: str) -> TokenPayload:
    """Decode and validate a JWT token."""
    secret = settings.nextauth_secret or settings.session_secret or "dev-secret"
    try:
        payload = jwt.decode(token, secret, algorithms=[ALGORITHM])
        return TokenPayload(**payload)
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )


# =============================================================================
# API Key Authentication
# =============================================================================

security_router = HTTPBearer(auto_error=False)


class APIKeyCredentials(BaseModel):
    """API key credentials model."""

    api_key: str
    owner: str | None = None


def verify_api_key(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(security_router),
    ] = None,
) -> str | None:
    """
    Verify Bearer token or API key.
    Returns the subject (user/session ID) if valid, None otherwise.
    """
    if credentials is None:
        return None

    token = credentials.credentials

    # Check if it's a Bearer JWT
    try:
        payload = decode_token(token)
        return payload.sub
    except HTTPException:
        pass

    # Check if it's a simple API key (for internal services)
    # In production, API keys would be stored in the database
    if token.startswith("rcn_api_"):
        return token

    return None


def require_auth(
    subject: Annotated[
        str | None,
        Depends(verify_api_key),
    ] = None,
) -> str:
    """Require authentication — raises 401 if not authenticated."""
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return subject


# =============================================================================
# Roles & Scopes
# =============================================================================


class Role:
    """Role constants."""

    ADMIN = "admin"
    RESEARCHER = "researcher"
    VIEWER = "viewer"


class Scope:
    """Permission scope constants."""

    # Pipeline scopes
    PIPELINE_CREATE = "pipeline:create"
    PIPELINE_READ = "pipeline:read"
    PIPELINE_WRITE = "pipeline:write"
    PIPELINE_DELETE = "pipeline:delete"
    PIPELINE_EXECUTE = "pipeline:execute"

    # Artifact scopes
    ARTIFACT_READ = "artifact:read"
    ARTIFACT_WRITE = "artifact:write"
    ARTIFACT_DELETE = "artifact:delete"

    # Admin scopes
    ADMIN_USERS = "admin:users"
    ADMIN_SYSTEM = "admin:system"


# Role → default scopes mapping
ROLE_DEFAULT_SCOPES: dict[str, list[str]] = {
    Role.ADMIN: [
        Scope.PIPELINE_CREATE,
        Scope.PIPELINE_READ,
        Scope.PIPELINE_WRITE,
        Scope.PIPELINE_DELETE,
        Scope.PIPELINE_EXECUTE,
        Scope.ARTIFACT_READ,
        Scope.ARTIFACT_WRITE,
        Scope.ARTIFACT_DELETE,
        Scope.ADMIN_USERS,
        Scope.ADMIN_SYSTEM,
    ],
    Role.RESEARCHER: [
        Scope.PIPELINE_CREATE,
        Scope.PIPELINE_READ,
        Scope.PIPELINE_WRITE,
        Scope.PIPELINE_DELETE,
        Scope.PIPELINE_EXECUTE,
        Scope.ARTIFACT_READ,
        Scope.ARTIFACT_WRITE,
    ],
    Role.VIEWER: [
        Scope.PIPELINE_READ,
        Scope.ARTIFACT_READ,
    ],
}


def generate_api_key() -> str:
    """Generate a new random API key."""
    return f"rcn_api_{secrets.token_urlsafe(32)}"


def require_scope(
    required_scope: str,
    token: Annotated[TokenPayload, Depends(decode_token)],
) -> TokenPayload:
    """Require a specific scope in the token."""
    if required_scope not in token.scopes and Role.ADMIN not in token.scopes:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing required scope: {required_scope}",
        )
    return token


__all__ = [
    "hash_password",
    "verify_password",
    "create_access_token",
    "create_refresh_token",
    "create_session_token",
    "decode_token",
    "verify_api_key",
    "require_auth",
    "require_scope",
    "Role",
    "Scope",
    "ROLE_DEFAULT_SCOPES",
    "generate_api_key",
    "ALGORITHM",
]
