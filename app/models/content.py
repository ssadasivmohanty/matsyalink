"""MatsyaLink — Learning Content Models: Videos, Webinars, PDF Guides"""

import uuid
from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Video(db.Model):
    __tablename__ = "videos"
    __table_args__ = (
        db.Index("idx_videos_category", "category", "language", "is_approved"),
    )

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    uploaded_by  = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    category     = db.Column(db.String(50), nullable=False)
    language     = db.Column(db.String(10), nullable=False)
    youtube_url  = db.Column(db.String(500), nullable=False)
    thumbnail_url = db.Column(db.String(500))
    duration_seconds = db.Column(db.Integer)
    view_count   = db.Column(db.Integer, default=0, nullable=False)
    avg_rating   = db.Column(db.Numeric(3, 2), default=0)
    rating_count = db.Column(db.Integer, default=0, nullable=False)
    is_approved  = db.Column(db.Boolean, default=False, nullable=False)
    uploaded_at  = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    uploader  = db.relationship("User")
    bookmarks = db.relationship("VideoBookmark", back_populates="video", cascade="all, delete-orphan")
    ratings   = db.relationship("VideoRating",   back_populates="video", cascade="all, delete-orphan")


class VideoBookmark(db.Model):
    __tablename__ = "video_bookmarks"
    __table_args__ = (
        db.UniqueConstraint("user_id", "video_id", name="uq_video_bookmark"),
    )

    id            = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id       = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    video_id      = db.Column(db.UUID(as_uuid=True), db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    bookmarked_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user  = db.relationship("User")
    video = db.relationship("Video", back_populates="bookmarks")


class VideoRating(db.Model):
    __tablename__ = "video_ratings"
    __table_args__ = (
        db.UniqueConstraint("user_id", "video_id", name="uq_video_rating"),
    )

    id       = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id  = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    video_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    stars    = db.Column(db.SmallInteger, db.CheckConstraint("stars BETWEEN 1 AND 5"), nullable=False)
    rated_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    user  = db.relationship("User")
    video = db.relationship("Video", back_populates="ratings")


class Webinar(db.Model):
    __tablename__ = "webinars"

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_by   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    scheduled_at = db.Column(db.DateTime(timezone=True), nullable=False)
    meet_url     = db.Column(db.String(500), nullable=False)
    district     = db.Column(db.String(100))
    state        = db.Column(db.String(50))
    is_cancelled = db.Column(db.Boolean, default=False, nullable=False)
    created_at   = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    host = db.relationship("User")


class PDFGuide(db.Model):
    __tablename__ = "pdf_guides"

    id             = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    uploaded_by    = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    title          = db.Column(db.String(200), nullable=False)
    category       = db.Column(db.String(50), nullable=False)
    language       = db.Column(db.String(10), nullable=False)
    file_url       = db.Column(db.String(500), nullable=False)
    download_count = db.Column(db.Integer, default=0, nullable=False)
    uploaded_at    = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    uploader = db.relationship("User")
