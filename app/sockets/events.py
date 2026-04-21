"""
MatsyaLink — Socket.IO Event Handlers
Real-time events: messaging, notifications, online presence.
"""

from flask import request
from flask_jwt_extended import decode_token
from app.extensions import socketio, db
from app.models.user import User

# Track online users: {user_id: socket_id}
online_users = {}


def _get_user_from_token(token: str):
    try:
        data = decode_token(token)
        return User.query.get(data["sub"])
    except Exception:
        return None


@socketio.on("connect")
def handle_connect(auth):
    token = (auth or {}).get("token")
    user  = _get_user_from_token(token) if token else None
    if not user:
        return False  # Reject connection
    online_users[str(user.id)] = request.sid
    socketio.emit("user_online", {"user_id": str(user.id)}, broadcast=True, skip_sid=request.sid)


@socketio.on("disconnect")
def handle_disconnect():
    uid = next((k for k, v in online_users.items() if v == request.sid), None)
    if uid:
        del online_users[uid]
        socketio.emit("user_offline", {"user_id": uid}, broadcast=True)


@socketio.on("send_message")
def handle_send_message(data):
    """
    Client emits: { receiver_id, body, token }
    Server saves the message and emits to receiver's socket.
    """
    user = _get_user_from_token(data.get("token"))
    if not user:
        return

    from app.models.community import Message
    msg = Message(
        sender_id=user.id,
        receiver_id=data["receiver_id"],
        body=data["body"],
    )
    db.session.add(msg)
    db.session.commit()

    payload = {
        "id":          str(msg.id),
        "sender_id":   str(user.id),
        "sender_name": user.full_name,
        "body":        msg.body,
        "created_at":  msg.created_at.isoformat(),
    }
    # Emit to receiver if online
    receiver_sid = online_users.get(data["receiver_id"])
    if receiver_sid:
        socketio.emit("new_message", payload, to=receiver_sid)
    # Echo back to sender
    socketio.emit("message_sent", payload, to=request.sid)


@socketio.on("join_room")
def handle_join_room(data):
    """Let a user join a SHG group room."""
    room = f"shg_{data.get('group_id')}"
    socketio.server.enter_room(request.sid, room)
    socketio.emit("room_joined", {"room": room}, to=request.sid)


@socketio.on("send_group_message")
def handle_group_message(data):
    user = _get_user_from_token(data.get("token"))
    if not user:
        return

    from app.models.community import GroupMessage, SHGMembership
    group_id = data.get("group_id")
    # Verify membership
    member = SHGMembership.query.filter_by(user_id=user.id, group_id=group_id).first()
    if not member:
        return

    msg = GroupMessage(group_id=group_id, sender_id=user.id, body=data["body"])
    db.session.add(msg)
    db.session.commit()

    room = f"shg_{group_id}"
    socketio.emit("new_group_message", {
        "id":          str(msg.id),
        "sender_id":   str(user.id),
        "sender_name": user.full_name,
        "body":        msg.body,
        "created_at":  msg.created_at.isoformat(),
    }, to=room)


@socketio.on("mark_read")
def handle_mark_read(data):
    """Mark a direct message as read."""
    user = _get_user_from_token(data.get("token"))
    if not user:
        return
    from app.models.community import Message
    from datetime import datetime, timezone
    msg = Message.query.get(data.get("message_id"))
    if msg and str(msg.receiver_id) == str(user.id):
        msg.is_read = True
        msg.read_at = datetime.now(timezone.utc)
        db.session.commit()
        sender_sid = online_users.get(str(msg.sender_id))
        if sender_sid:
            socketio.emit("message_read", {"message_id": str(msg.id)}, to=sender_sid)
