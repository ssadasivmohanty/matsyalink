"""MatsyaLink — Auth Service: registration, login, token management."""

from datetime import datetime, timezone, timedelta
from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token
from app.extensions import db
from app.models.user import User, UserProfile, GovtOfficial, Session


def register_user(data: dict) -> User:
    """Create a new user and an empty profile. Raises ValueError on duplicate mobile."""
    if User.query.filter_by(mobile=data["mobile"]).first():
        raise ValueError("A user with this mobile number already exists.")

    user = User(
        mobile=data["mobile"],
        full_name=data["full_name"],
        role=data["role"],
        state=data["state"],
        district=data["district"],
        language=data.get("language", "en"),
    )
    db.session.add(user)
    db.session.flush()  # Get user.id before commit

    profile = UserProfile(user_id=user.id)
    db.session.add(profile)

    if data["role"] == "govt_official" and "employee_id" in data:
        official = GovtOfficial(
            user_id=user.id,
            employee_id=data["employee_id"],
            department=data.get("department", ""),
            designation=data.get("designation", ""),
            district=data["district"],
            state=data["state"],
        )
        db.session.add(official)

    db.session.commit()
    return user


def verify_and_activate(mobile: str) -> User:
    """Mark a user's account as verified after successful OTP check."""
    user = User.query.filter_by(mobile=mobile).first()
    if not user:
        raise ValueError("User not found.")
    user.is_verified = True
    db.session.commit()
    return user


def generate_tokens(user: User, device_info: str = None, ip: str = None) -> dict:
    """Issue access + refresh tokens and persist the refresh token."""
    access_token  = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    cfg = current_app.config
    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=cfg["JWT_REFRESH_TOKEN_EXPIRES"].total_seconds()
    )
    session = Session(
        user_id=user.id,
        refresh_token=refresh_token,
        expires_at=expires_at,
        device_info=device_info,
        ip_address=ip,
    )
    db.session.add(session)
    db.session.commit()

    return {
        "access_token":  access_token,
        "refresh_token": refresh_token,
        "token_type":    "Bearer",
        "expires_in":    int(cfg["JWT_ACCESS_TOKEN_EXPIRES"].total_seconds()),
        "user":          user.to_dict(),
    }


def revoke_refresh_token(refresh_token: str) -> bool:
    """Delete a refresh token (logout). Returns True if found and deleted."""
    session = Session.query.filter_by(refresh_token=refresh_token).first()
    if session:
        db.session.delete(session)
        db.session.commit()
        return True
    return False
