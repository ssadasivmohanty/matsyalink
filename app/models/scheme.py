"""MatsyaLink — Government Scheme Models"""

import uuid
from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


SCHEME_STATUSES = ("applied", "under_review", "approved", "rejected", "withdrawn")
SCHEME_CATEGORIES = ("subsidy", "loan", "insurance", "infrastructure", "training")


class Scheme(db.Model):
    __tablename__ = "schemes"
    __table_args__ = (
        db.Index("idx_schemes_state_cat", "state", "category", "is_active"),
    )

    id                  = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name                = db.Column(db.String(200), nullable=False)
    description         = db.Column(db.Text, nullable=False)
    category            = db.Column(db.String(30), nullable=False)
    state               = db.Column(db.String(50), nullable=False)
    level               = db.Column(db.String(20), default="central")
    eligibility_criteria = db.Column(db.JSON, nullable=False, default=dict)
    required_documents  = db.Column(db.JSON, nullable=False, default=list)
    max_benefit_amount  = db.Column(db.Numeric(12, 2))
    subsidy_percentage  = db.Column(db.Numeric(5, 2))
    interest_rate       = db.Column(db.Numeric(5, 2))
    application_deadline = db.Column(db.Date)
    ministry            = db.Column(db.String(150))
    scheme_url          = db.Column(db.String(500))
    is_active           = db.Column(db.Boolean, default=True, nullable=False)
    created_by          = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    created_at          = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at          = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    applications = db.relationship("SchemeApplication", back_populates="scheme", cascade="all, delete-orphan")
    creator      = db.relationship("User", foreign_keys=[created_by])

    def is_open(self):
        from datetime import date
        if not self.application_deadline:
            return True
        return self.application_deadline >= date.today()


class SchemeApplication(db.Model):
    __tablename__ = "scheme_applications"
    __table_args__ = (
        db.UniqueConstraint("user_id", "scheme_id", name="uq_user_scheme"),
        db.Index("idx_applications_user", "user_id", "status"),
    )

    id                 = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id            = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    scheme_id          = db.Column(db.UUID(as_uuid=True), db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False)
    status             = db.Column(db.String(20), default="applied", nullable=False)
    checklist_progress = db.Column(db.JSON, default=dict)
    notes              = db.Column(db.Text)
    applied_at         = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    last_updated       = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user   = db.relationship("User", back_populates="scheme_apps")
    scheme = db.relationship("Scheme", back_populates="applications")
    history = db.relationship("ApplicationStatusHistory", back_populates="application", cascade="all, delete-orphan")


class ApplicationStatusHistory(db.Model):
    __tablename__ = "application_status_history"

    id             = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("scheme_applications.id", ondelete="CASCADE"), nullable=False)
    old_status     = db.Column(db.String(20))
    new_status     = db.Column(db.String(20), nullable=False)
    comment        = db.Column(db.Text)
    changed_by     = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    changed_at     = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    application = db.relationship("SchemeApplication", back_populates="history")
    changer     = db.relationship("User", foreign_keys=[changed_by])


class SchemeReminder(db.Model):
    __tablename__ = "scheme_reminders"

    id        = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    scheme_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False)
    remind_at = db.Column(db.DateTime(timezone=True), nullable=False)
    is_sent   = db.Column(db.Boolean, default=False, nullable=False)

    user   = db.relationship("User")
    scheme = db.relationship("Scheme")
