"""
MatsyaLink — Auth API Routes
POST /api/v1/auth/register
POST /api/v1/auth/send-otp
POST /api/v1/auth/verify-otp
POST /api/v1/auth/refresh
POST /api/v1/auth/logout
GET  /api/v1/auth/me
PUT  /api/v1/auth/me
"""

from flask import Blueprint, request, g
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.utils.responses import success_response, created_response, error_response
from app.utils.validators import validate_mobile, validate_role
from app.utils.decorators import get_current_user
from app.services.auth_service import register_user, verify_and_activate, generate_tokens, revoke_refresh_token
from app.services.otp_service import create_and_send_otp, verify_otp

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/send-otp")
def send_otp():
    """
    Step 1: Send OTP to mobile number.
    ---
    tags: [Auth]
    parameters:
      - in: body
        schema:
          required: [mobile]
          properties:
            mobile: {type: string, example: "+919876543210"}
    responses:
      200:
        description: OTP sent successfully.
    """
    data = request.get_json() or {}
    mobile = data.get("mobile", "").strip()

    if not validate_mobile(mobile):
        return error_response("Invalid mobile number. Use format: +91XXXXXXXXXX", 422)

    result = create_and_send_otp(mobile)
    return success_response(data=result, message="OTP sent to your mobile number.")


@auth_bp.post("/register")
def register():
    """
    Register a new user and send OTP for verification.
    ---
    tags: [Auth]
    """
    data = request.get_json() or {}
    required = ["mobile", "full_name", "role", "state", "district"]
    missing  = [f for f in required if not data.get(f)]
    if missing:
        return error_response(f"Missing required fields: {', '.join(missing)}", 422)

    if not validate_mobile(data["mobile"]):
        return error_response("Invalid mobile number format.", 422)
    if not validate_role(data["role"]):
        return error_response("Invalid role.", 422)

    try:
        user = register_user(data)
    except ValueError as e:
        return error_response(str(e), 409)

    create_and_send_otp(data["mobile"])
    return created_response(
        data={"user_id": str(user.id), "mobile": user.mobile},
        message="Registration successful. Please verify your mobile with the OTP sent."
    )


@auth_bp.post("/verify-otp")
def verify_otp_and_login():
    """
    Verify OTP and receive JWT tokens.
    ---
    tags: [Auth]
    """
    data   = request.get_json() or {}
    mobile = data.get("mobile", "").strip()
    otp    = data.get("otp", "").strip()

    if not mobile or not otp:
        return error_response("mobile and otp are required.", 422)

    ok, reason = verify_otp(mobile, otp)
    if not ok:
        return error_response(reason, 401)

    from app.models.user import User
    user = User.query.filter_by(mobile=mobile).first()
    if not user:
        return error_response("User not found. Please register first.", 404)

    if not user.is_verified:
        user = verify_and_activate(mobile)

    tokens = generate_tokens(
        user,
        device_info=request.headers.get("User-Agent"),
        ip=request.remote_addr,
    )
    return success_response(data=tokens, message="Login successful.")


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh_token():
    """Issue a new access token using the refresh token."""
    from flask_jwt_extended import create_access_token
    user_id = get_jwt_identity()
    new_token = create_access_token(identity=user_id)
    return success_response(data={"access_token": new_token}, message="Token refreshed.")


@auth_bp.post("/logout")
@jwt_required()
def logout():
    """Revoke refresh token to log out."""
    data          = request.get_json() or {}
    refresh_token = data.get("refresh_token")
    if refresh_token:
        revoke_refresh_token(refresh_token)
    return success_response(message="Logged out successfully.")


@auth_bp.get("/me")
@jwt_required()
def get_me():
    """Get the current authenticated user's profile."""
    user = get_current_user()
    if not user:
        return error_response("User not found.", 404)
    data = user.to_dict()
    if user.profile:
        data["profile"] = {
            "boat_license_no":  user.profile.boat_license_no,
            "land_size_acres":  float(user.profile.land_size_acres) if user.profile.land_size_acres else None,
            "fish_types":       user.profile.fish_types or [],
            "village":          user.profile.village,
            "latitude":         float(user.profile.latitude) if user.profile.latitude else None,
            "longitude":        float(user.profile.longitude) if user.profile.longitude else None,
            "bio":              user.profile.bio,
            "profile_photo_url": user.profile.profile_photo_url,
        }
    if user.official_info:
        data["official"] = {
            "employee_id": user.official_info.employee_id,
            "department":  user.official_info.department,
            "designation": user.official_info.designation,
            "is_approved": user.official_info.is_approved,
        }
    return success_response(data=data)


@auth_bp.put("/me")
@jwt_required()
def update_me():
    """Update the current user's profile."""
    user = get_current_user()
    if not user:
        return error_response("User not found.", 404)

    data    = request.get_json() or {}
    allowed = ["full_name", "language", "state", "district"]
    for field in allowed:
        if field in data:
            setattr(user, field, data[field])

    if user.profile:
        profile_fields = ["boat_license_no", "land_size_acres", "fish_types",
                          "village", "latitude", "longitude", "bio"]
        for f in profile_fields:
            if f in data:
                setattr(user.profile, f, data[f])

    from app.extensions import db
    db.session.commit()
    return success_response(data=user.to_dict(), message="Profile updated successfully.")
