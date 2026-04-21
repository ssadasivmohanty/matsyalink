"""
MatsyaLink — User Models
Covers: users, user_profiles, govt_officials, sessions, otp_logs
"""

import uuid
from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id          = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    mobile      = db.Column(db.String(15), unique=True, nullable=False, index=True)
    full_name   = db.Column(db.String(100), nullable=False)
    role        = db.Column(
        db.String(20),
        db.CheckConstraint("role IN ('fisherman','fish_farmer','govt_official','market_vendor','admin')"),
        nullable=False
    )
    state       = db.Column(db.String(50), nullable=False)
    district    = db.Column(db.String(100), nullable=False, index=True)
    language    = db.Column(db.String(10), default="en", nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_active   = db.Column(db.Boolean, default=True, nullable=False)
    created_at  = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at  = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    # ── Relationships ────────────────────────────────────────────
    profile         = db.relationship("UserProfile",   back_populates="user", uselist=False, cascade="all, delete-orphan")
    official_info   = db.relationship("GovtOfficial", foreign_keys="GovtOfficial.user_id",  back_populates="user", uselist=False, cascade="all, delete-orphan")
    approved_officials = db.relationship("GovtOfficial", foreign_keys="GovtOfficial.approved_by", back_populates="approver")
    sessions        = db.relationship("Session",       back_populates="user", cascade="all, delete-orphan")
    catch_listings  = db.relationship("CatchListing",  back_populates="user", cascade="all, delete-orphan")
    scheme_apps     = db.relationship("SchemeApplication", back_populates="user")
    sent_messages   = db.relationship("Message", foreign_keys="Message.sender_id",   back_populates="sender")
    recv_messages   = db.relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
    notifications   = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.mobile} [{self.role}]>"

    def is_official(self):
        return self.role == "govt_official"

    def is_admin(self):
        return self.role == "admin"

    def to_dict(self):
        return {
            "id":         str(self.id),
            "mobile":     self.mobile,
            "full_name":  self.full_name,
            "role":       self.role,
            "state":      self.state,
            "district":   self.district,
            "language":   self.language,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat(),
        }


class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id                = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id           = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    boat_license_no   = db.Column(db.String(30))
    land_size_acres   = db.Column(db.Numeric(8, 2))
    fish_types        = db.Column(db.ARRAY(db.String(50)))
    village           = db.Column(db.String(100))
    latitude          = db.Column(db.Numeric(10, 7))
    longitude         = db.Column(db.Numeric(10, 7))
    bio               = db.Column(db.Text)
    profile_photo_url = db.Column(db.String(500))
    updated_at        = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="profile")

    def __repr__(self):
        return f"<UserProfile user_id={self.user_id}>"


class GovtOfficial(db.Model):
    __tablename__ = "govt_officials"

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id      = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    employee_id  = db.Column(db.String(50), unique=True, nullable=False)
    department   = db.Column(db.String(100), nullable=False)
    designation  = db.Column(db.String(100), nullable=False)
    district     = db.Column(db.String(100), nullable=False)
    state        = db.Column(db.String(50), nullable=False)
    is_approved  = db.Column(db.Boolean, default=False, nullable=False)
    approved_at  = db.Column(db.DateTime(timezone=True))
    approved_by  = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))

    user         = db.relationship("User", foreign_keys=[user_id], back_populates="official_info")
    approver     = db.relationship("User", foreign_keys=[approved_by], back_populates="approved_officials")

    def __repr__(self):
        return f"<GovtOfficial {self.designation} - {self.district}>"


class Session(db.Model):
    __tablename__ = "sessions"

    id            = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id       = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    refresh_token = db.Column(db.Text, unique=True, nullable=False)
    expires_at    = db.Column(db.DateTime(timezone=True), nullable=False)
    device_info   = db.Column(db.String(200))
    ip_address    = db.Column(db.String(45))
    created_at    = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="sessions")

    def is_expired(self):
        return datetime.now(timezone.utc) > self.expires_at.replace(tzinfo=timezone.utc)


class OtpLog(db.Model):
    __tablename__ = "otp_logs"

    id            = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    mobile        = db.Column(db.String(15), nullable=False, index=True)
    otp_hash      = db.Column(db.String(100), nullable=False)
    expires_at    = db.Column(db.DateTime(timezone=True), nullable=False)
    is_used       = db.Column(db.Boolean, default=False, nullable=False)
    attempt_count = db.Column(db.SmallInteger, default=0, nullable=False)
    created_at    = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def is_expired(self):
        return datetime.now(timezone.utc) > self.expires_at.replace(tzinfo=timezone.utc)

    def is_maxed_out(self, max_attempts: int = 3):
        return self.attempt_count >= max_attempts
