"""
MatsyaLink — Custom Route Decorators
Wrappers for role-based access control and common guards.
"""

from functools import wraps
from flask import g
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.utils.responses import error_response


def require_role(*allowed_roles):
    """Restrict endpoint to users with one of the specified roles."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            from app.models.user import User
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if not user or not user.is_active:
                return error_response("User account not found or inactive.", 401)
            if user.role not in allowed_roles:
                return error_response(
                    f"Access denied. Requires one of: {', '.join(allowed_roles)}.", 403
                )
            g.current_user = user
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def require_verified_official(fn):
    """Only approved govt officials can access this endpoint."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        from app.models.user import User
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != "govt_official":
            return error_response("Access denied. Government officials only.", 403)
        if not user.official_info or not user.official_info.is_approved:
            return error_response("Your official account is pending admin approval.", 403)
        g.current_user = user
        return fn(*args, **kwargs)
    return wrapper


def get_current_user():
    """Helper to fetch the current JWT user from the database."""
    from app.models.user import User
    user_id = get_jwt_identity()
    return User.query.get(user_id)
