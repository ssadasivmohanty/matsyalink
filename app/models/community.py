"""MatsyaLink — Community, Messaging & Grievance Models"""

import uuid
from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Message(db.Model):
    __tablename__ = "messages"
    __table_args__ = (
        db.Index("idx_messages_conversation", "sender_id", "receiver_id", "created_at"),
    )

    id          = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sender_id   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    receiver_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    body        = db.Column(db.Text, nullable=False)
    is_read     = db.Column(db.Boolean, default=False, nullable=False)
    read_at     = db.Column(db.DateTime(timezone=True))
    created_at  = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    sender   = db.relationship("User", foreign_keys=[sender_id],   back_populates="sent_messages")
    receiver = db.relationship("User", foreign_keys=[receiver_id], back_populates="recv_messages")


class SHGGroup(db.Model):
    __tablename__ = "shg_groups"

    id         = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name       = db.Column(db.String(150), nullable=False)
    district   = db.Column(db.String(100), nullable=False)
    state      = db.Column(db.String(50), nullable=False)
    created_by = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    is_active  = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    creator     = db.relationship("User", foreign_keys=[created_by])
    memberships = db.relationship("SHGMembership", back_populates="group", cascade="all, delete-orphan")
    messages    = db.relationship("GroupMessage", back_populates="group", cascade="all, delete-orphan")


class SHGMembership(db.Model):
    __tablename__ = "shg_memberships"
    __table_args__ = (
        db.UniqueConstraint("group_id", "user_id", name="uq_shg_member"),
    )

    id        = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    group_id  = db.Column(db.UUID(as_uuid=True), db.ForeignKey("shg_groups.id", ondelete="CASCADE"), nullable=False)
    user_id   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role      = db.Column(db.String(20), default="member")
    joined_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    group = db.relationship("SHGGroup", back_populates="memberships")
    user  = db.relationship("User")


class GroupMessage(db.Model):
    __tablename__ = "group_messages"

    id         = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    group_id   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("shg_groups.id", ondelete="CASCADE"), nullable=False)
    sender_id  = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    body       = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    group  = db.relationship("SHGGroup", back_populates="messages")
    sender = db.relationship("User")


class ForumPost(db.Model):
    __tablename__ = "forum_posts"
    __table_args__ = (
        db.Index("idx_forum_posts_created", "created_at"),
    )

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id      = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    title        = db.Column(db.String(200), nullable=False)
    body         = db.Column(db.Text, nullable=False)
    tags         = db.Column(db.ARRAY(db.String(30)))
    upvote_count = db.Column(db.Integer, default=0, nullable=False)
    is_pinned    = db.Column(db.Boolean, default=False, nullable=False)
    is_closed    = db.Column(db.Boolean, default=False, nullable=False)
    created_at   = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at   = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    author  = db.relationship("User")
    replies = db.relationship("ForumReply", back_populates="post", cascade="all, delete-orphan")


class ForumReply(db.Model):
    __tablename__ = "forum_replies"

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    post_id      = db.Column(db.UUID(as_uuid=True), db.ForeignKey("forum_posts.id", ondelete="CASCADE"), nullable=False)
    user_id      = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    body         = db.Column(db.Text, nullable=False)
    upvote_count = db.Column(db.Integer, default=0, nullable=False)
    is_accepted  = db.Column(db.Boolean, default=False, nullable=False)
    created_at   = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    post   = db.relationship("ForumPost", back_populates="replies")
    author = db.relationship("User")


class Grievance(db.Model):
    __tablename__ = "grievances"
    __table_args__ = (
        db.Index("idx_grievances_assigned", "assigned_to", "status"),
    )

    id          = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id     = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assigned_to = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    category    = db.Column(db.String(50), nullable=False)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority    = db.Column(db.String(10), default="medium", nullable=False)
    status      = db.Column(db.String(20), default="submitted", nullable=False)
    file_urls   = db.Column(db.ARRAY(db.String(500)))
    created_at  = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    resolved_at = db.Column(db.DateTime(timezone=True))

    submitter = db.relationship("User", foreign_keys=[user_id])
    assignee  = db.relationship("User", foreign_keys=[assigned_to])
    updates   = db.relationship("GrievanceUpdate", back_populates="grievance", cascade="all, delete-orphan")


class GrievanceUpdate(db.Model):
    __tablename__ = "grievance_updates"

    id           = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    grievance_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("grievances.id", ondelete="CASCADE"), nullable=False)
    updated_by   = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="SET NULL"))
    old_status   = db.Column(db.String(20))
    new_status   = db.Column(db.String(20), nullable=False)
    comment      = db.Column(db.Text)
    updated_at   = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    grievance = db.relationship("Grievance", back_populates="updates")
    updater   = db.relationship("User")
