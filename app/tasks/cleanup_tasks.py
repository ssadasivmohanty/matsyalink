"""MatsyaLink — Background tasks: cleanup expired records."""

from app.tasks.celery_app import celery


@celery.task(name="app.tasks.cleanup_tasks.cleanup_expired_otps")
def cleanup_expired_otps():
    """Delete OTP logs older than 24 hours. Runs daily."""
    from datetime import datetime, timezone, timedelta
    from app.extensions import db
    from app.models.user import OtpLog

    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    deleted = OtpLog.query.filter(OtpLog.expires_at < cutoff).delete()
    db.session.commit()
    return {"deleted_otps": deleted}


@celery.task(name="app.tasks.cleanup_tasks.cleanup_expired_catch_listings")
def cleanup_expired_catch_listings():
    """Mark expired catch listings as inactive. Runs hourly."""
    from datetime import datetime, timezone
    from app.extensions import db
    from app.models.market import CatchListing

    now = datetime.now(timezone.utc)
    expired = CatchListing.query.filter(
        CatchListing.available_until < now,
        CatchListing.is_active == True  # noqa: E712
    ).all()
    for listing in expired:
        listing.is_active = False
    db.session.commit()
    return {"expired_listings": len(expired)}


@celery.task(name="app.tasks.cleanup_tasks.cleanup_expired_sessions")
def cleanup_expired_sessions():
    """Remove expired JWT refresh token sessions. Runs daily."""
    from datetime import datetime, timezone
    from app.extensions import db
    from app.models.user import Session

    now = datetime.now(timezone.utc)
    deleted = Session.query.filter(Session.expires_at < now).delete()
    db.session.commit()
    return {"deleted_sessions": deleted}
