"""MatsyaLink — Background task: send pending scheme deadline reminders."""

from datetime import datetime, timezone
from app.tasks.celery_app import celery


@celery.task(name="app.tasks.notification_tasks.send_scheme_reminders")
def send_scheme_reminders():
    """
    Check scheme_reminders and send notifications for any due reminders.
    Runs every hour via Celery Beat.
    """
    from app.extensions import db
    from app.models.scheme import SchemeReminder
    from app.models.facility import Notification

    now = datetime.now(timezone.utc)
    due = SchemeReminder.query.filter(
        SchemeReminder.remind_at <= now,
        SchemeReminder.is_sent == False  # noqa: E712
    ).all()

    sent = 0
    for reminder in due:
        notif = Notification(
            user_id=reminder.user_id,
            type="scheme_deadline",
            title=f"Scheme deadline approaching: {reminder.scheme.name}",
            body=(
                f"The application deadline for '{reminder.scheme.name}' "
                f"is on {reminder.scheme.application_deadline}. Apply now!"
            ),
            reference_id=reminder.scheme_id,
            reference_type="schemes",
        )
        db.session.add(notif)
        reminder.is_sent = True
        sent += 1

    db.session.commit()
    return {"sent": sent}


@celery.task(name="app.tasks.notification_tasks.send_weather_alert")
def send_weather_alert(district: str, state: str, alert_message: str):
    """
    Broadcast a weather alert notification to all active users in a district.
    Called manually when a severe weather event is detected.
    """
    from app.extensions import db
    from app.models.user import User
    from app.models.facility import Notification

    users = User.query.filter_by(district=district, state=state, is_active=True).all()
    for user in users:
        notif = Notification(
            user_id=user.id,
            type="weather_alert",
            title="Weather Alert for your area",
            body=alert_message,
            reference_type="weather",
        )
        db.session.add(notif)
    db.session.commit()
    return {"notified": len(users)}
