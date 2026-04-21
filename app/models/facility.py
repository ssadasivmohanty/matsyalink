"""MatsyaLink — Facility, Notification & Push Subscription Models"""

import uuid
from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Facility(db.Model):
    __tablename__ = "facilities"
    __table_args__ = (
        db.Index("idx_facilities_district", "district", "facility_type"),
    )

    id               = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name             = db.Column(db.String(150), nullable=False)
    facility_type    = db.Column(db.String(50), nullable=False)
    address          = db.Column(db.Text, nullable=False)
    district         = db.Column(db.String(100), nullable=False)
    state            = db.Column(db.String(50), nullable=False)
    latitude         = db.Column(db.Numeric(10, 7))
    longitude        = db.Column(db.Numeric(10, 7))
    contact_number   = db.Column(db.String(15))
    operating_hours  = db.Column(db.String(150))
    services_offered = db.Column(db.Text)
    is_active        = db.Column(db.Boolean, default=True, nullable=False)
    added_by         = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    created_at       = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at       = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    adder = db.relationship("User")


class OfficialDirectory(db.Model):
    __tablename__ = "official_directory"

    id            = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id       = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    display_name  = db.Column(db.String(100), nullable=False)
    designation   = db.Column(db.String(100), nullable=False)
    department    = db.Column(db.String(100), nullable=False)
    district      = db.Column(db.String(100), nullable=False)
    state         = db.Column(db.String(50), nullable=False)
    contact_number = db.Column(db.String(15))
    show_contact  = db.Column(db.Boolean, default=True, nullable=False)
    updated_at    = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = db.relationship("User")


class Notification(db.Model):
    __tablename__ = "notifications"
    __table_args__ = (
        db.Index("idx_notifications_user", "user_id", "is_read"),
    )

    id             = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id        = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type           = db.Column(db.String(50), nullable=False)
    title          = db.Column(db.String(200), nullable=False)
    body           = db.Column(db.Text, nullable=False)
    reference_id   = db.Column(db.UUID(as_uuid=True))
    reference_type = db.Column(db.String(50))
    is_read        = db.Column(db.Boolean, default=False, nullable=False)
    created_at     = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="notifications")


class PushSubscription(db.Model):
    __tablename__ = "push_subscriptions"

    id         = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id    = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    endpoint   = db.Column(db.Text, nullable=False)
    p256dh_key = db.Column(db.Text, nullable=False)
    auth_key   = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user = db.relationship("User")
