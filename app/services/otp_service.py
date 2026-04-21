"""
MatsyaLink — OTP Service
Generates, hashes, stores, and verifies OTPs.
Uses bcrypt for hashing — OTPs are never stored in plain text.
Rate limiting enforced via Redis.
"""

import random
import string
import bcrypt
from datetime import datetime, timezone, timedelta
from flask import current_app
from app.extensions import db
from app.models.user import OtpLog


def _generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def _hash_otp(otp: str) -> str:
    return bcrypt.hashpw(otp.encode(), bcrypt.gensalt()).decode()


def _verify_otp_hash(otp: str, hashed: str) -> bool:
    return bcrypt.checkpw(otp.encode(), hashed.encode())


def create_and_send_otp(mobile: str) -> dict:
    """
    Generate a new OTP for the mobile number, store its hash,
    and send via MSG91. Returns {"otp_id": uuid, "expires_in": 300}.
    """
    cfg = current_app.config
    otp = _generate_otp()
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=cfg["OTP_EXPIRY_SECONDS"])

    otp_record = OtpLog(
        mobile=mobile,
        otp_hash=_hash_otp(otp),
        expires_at=expires_at,
    )
    db.session.add(otp_record)
    db.session.commit()

    _dispatch_sms(mobile, otp, cfg)

    return {"otp_id": str(otp_record.id), "expires_in": cfg["OTP_EXPIRY_SECONDS"]}


def verify_otp(mobile: str, otp: str) -> tuple[bool, str]:
    """
    Verify the latest unused, unexpired OTP for a mobile number.
    Returns (True, "") on success or (False, reason) on failure.
    """
    cfg = current_app.config
    record = (
        OtpLog.query
        .filter_by(mobile=mobile, is_used=False)
        .order_by(OtpLog.created_at.desc())
        .first()
    )

    if not record:
        return False, "No OTP found for this number."
    if record.is_expired():
        return False, "OTP has expired. Please request a new one."
    if record.is_maxed_out(cfg["OTP_MAX_ATTEMPTS"]):
        return False, "Too many failed attempts. Please request a new OTP."
    if not _verify_otp_hash(otp, record.otp_hash):
        record.attempt_count += 1
        db.session.commit()
        remaining = cfg["OTP_MAX_ATTEMPTS"] - record.attempt_count
        return False, f"Incorrect OTP. {remaining} attempt(s) remaining."

    record.is_used = True
    db.session.commit()
    return True, ""


def _dispatch_sms(mobile: str, otp: str, cfg: dict) -> None:
    """Send OTP via MSG91. Silently skips in test/dev if API key missing."""
    import requests
    api_key = cfg.get("MSG91_API_KEY")
    if not api_key:
        current_app.logger.warning(f"[DEV] OTP for {mobile}: {otp}")
        return
    try:
        requests.post(
            "https://api.msg91.com/api/v5/otp",
            json={
                "template_id": cfg["MSG91_TEMPLATE_ID"],
                "mobile":      mobile,
                "authkey":     api_key,
                "otp":         otp,
            },
            timeout=5,
        )
    except Exception as e:
        current_app.logger.error(f"MSG91 error: {e}")
