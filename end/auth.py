from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session as DBSession

from .database import get_db
from .database_models import User, Session as SessionModel
from .security import hash_password, verify_password, get_current_user
import hashlib
import secrets
import datetime

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "organization_owner"
    organization_id: int | None = None


@router.post("/register")
def register(
    request: RegisterRequest,
    db: DBSession = Depends(get_db)
):
    # Check whether email already exists
    existing_user = (
        db.query(User)
        .filter(User.email == request.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists."
        )

    # Hash password with Argon2id
    password_hash = hash_password(request.password)

    # Create user
    user = User(
        name=request.name,
        email=request.email,
        password_hash=password_hash,
        role=request.role,
        organization_id=request.organization_id,
        is_active=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "User registered successfully.",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "organization_id": user.organization_id
        }
    }
def create_session(db: DBSession, user_id: int) -> str:
    # Generate a cryptographically secure random token
    raw_token = secrets.token_urlsafe(32)

    # Store only the SHA-256 hash
    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    # Session expires after 7 days
    expires_at = (
        datetime.datetime.now(datetime.timezone.utc)
        + datetime.timedelta(days=7)
    )

    session = SessionModel(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at
    )

    db.add(session)
    db.commit()

    return raw_token

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/login")
def login(
    request: LoginRequest,
    db: DBSession = Depends(get_db)
):
    # Find user by email
    user = (
        db.query(User)
        .filter(User.email == request.email)
        .first()
    )

    # Do not reveal whether the email exists
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    # Check whether account is active
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This account is inactive."
        )

    # Verify password against Argon2id hash
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
        status_code=401,
        detail="Invalid email or password."
        )
    session_token = create_session(db, user.id)


    return {
        "message": "Login successful.",
        "session_token": session_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "organization_id": user.organization_id
        }
    }

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "message": "Session is valid.",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role,
            "organization_id": current_user.organization_id
        }
    }