from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError

import hashlib

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session as DBSession

from .database import get_db
from .database_models import Session as SessionModel, User

# ============================================================
# PASSWORD HASHING
# ============================================================

password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using Argon2id.

    The plaintext password must never be stored
    in the database.
    """

    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str
) -> bool:
    """
    Verify a plaintext password against its
    stored Argon2id hash.
    """

    try:

        return password_hasher.verify(
            password_hash,
            password
        )

    except (
        VerifyMismatchError,
        VerificationError
    ):

        return False


# ============================================================
# SESSION VALIDATION
# ============================================================

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: DBSession = Depends(get_db)
):
    """
    Validate an Atlas session token and return
    the authenticated user.
    """

    raw_token = credentials.credentials

    # Hash the token
    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    # Find the session
    session = (
        db.query(SessionModel)
        .filter(SessionModel.token_hash == token_hash)
        .first()
    )

    # Session does not exist
    if not session:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session."
        )

    # Session was revoked
    if session.revoked_at is not None:
        raise HTTPException(
            status_code=401,
            detail="Session has been revoked."
        )

    # Check whether the session has expired
    from datetime import datetime, timezone

    expires_at = session.expires_at

    # SQLite may return the datetime without timezone information.
    # Treat stored UTC timestamps as UTC before comparing.
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
        status_code=401,
        detail="Session has expired."
        )

    # Find the user who owns the session
    user = (
        db.query(User)
        .filter(User.id == session.user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account no longer exists."
        )

    # Make sure the account is still active
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This account is inactive."
        )

    return user



# ============================================================
# ROLE-BASED ACCESS CONTROL
# ============================================================

def require_role(*allowed_roles: str):
    """
    Create a dependency that allows access only to users
    with one of the specified roles.
    """

    def role_checker(
        current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to perform this action."
            )

        return current_user

    return role_checker