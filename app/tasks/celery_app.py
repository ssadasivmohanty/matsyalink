"""
MatsyaLink — Celery Application
Background task queue for weather refresh, notifications, and cleanup.
Run with: celery -A app.tasks.celery_app.celery worker --loglevel=info
"""

from celery import Celery
from flask import Flask


def make_celery(app: Flask) -> Celery:
    celery = Celery(
        app.import_name,
        broker=app.config["CELERY_BROKER_URL"],
        backend=app.config["CELERY_RESULT_BACKEND"],
        include=[
            "app.tasks.weather_tasks",
            "app.tasks.notification_tasks",
            "app.tasks.cleanup_tasks",
        ],
    )
    celery.conf.update(app.config)
    celery.conf.timezone = "Asia/Kolkata"

    # Beat schedule — periodic tasks
    celery.conf.beat_schedule = {
        "refresh-weather-every-25-min": {
            "task":     "app.tasks.weather_tasks.refresh_all_weather",
            "schedule": 25 * 60,  # seconds
        },
        "cleanup-expired-otps-daily": {
            "task":     "app.tasks.cleanup_tasks.cleanup_expired_otps",
            "schedule": 24 * 60 * 60,
        },
        "cleanup-expired-listings-hourly": {
            "task":     "app.tasks.cleanup_tasks.cleanup_expired_catch_listings",
            "schedule": 60 * 60,
        },
        "send-scheme-reminders-hourly": {
            "task":     "app.tasks.notification_tasks.send_scheme_reminders",
            "schedule": 60 * 60,
        },
    }

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


# Standalone celery instance for CLI usage
# Import this way: celery -A app.tasks.celery_app.celery worker
from app import create_app as _create_app
_flask_app = _create_app()
celery = make_celery(_flask_app)
