"""MatsyaLink — Background task: refresh weather cache for all active districts."""

from app.tasks.celery_app import celery


@celery.task(name="app.tasks.weather_tasks.refresh_all_weather", bind=True, max_retries=3)
def refresh_all_weather(self):
    """
    Fetch fresh weather data for every district that has registered users.
    Runs every 25 minutes via Celery Beat.
    """
    try:
        from app.extensions import db
        from app.models.user import User
        from app.services.weather_service import get_weather

        districts = (
            db.session.query(User.district, User.state)
            .filter_by(is_active=True)
            .distinct()
            .all()
        )
        for district, state in districts:
            try:
                get_weather(district, state)
            except Exception as e:
                print(f"[WeatherTask] Failed for {district}: {e}")

        return {"refreshed": len(districts)}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)
