"""MatsyaLink — Weather Service: fetches and caches OpenWeatherMap data."""

from datetime import datetime, timezone, timedelta
import requests
from flask import current_app
from app.extensions import db
from app.models.market import WeatherCache


def get_weather(district: str, state: str, lat: float = None, lon: float = None) -> dict:
    """
    Return weather data for a district.
    Serves from cache if data is < WEATHER_CACHE_TTL seconds old.
    Falls back to OpenWeatherMap API otherwise.
    """
    cache = WeatherCache.query.filter_by(district=district, state=state).first()
    ttl = current_app.config["WEATHER_CACHE_TTL"]
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=ttl)

    if cache and cache.fetched_at.replace(tzinfo=timezone.utc) > cutoff:
        return _format_response(cache)

    api_key = current_app.config.get("OPENWEATHER_API_KEY")
    if not api_key or (lat is None and lon is None):
        return _mock_weather(district)

    data = _fetch_from_api(lat, lon, api_key)
    cache = _upsert_cache(district, state, data, cache)
    return _format_response(cache)


def _fetch_from_api(lat: float, lon: float, api_key: str) -> dict:
    current = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"},
        timeout=5,
    ).json()
    forecast = requests.get(
        "https://api.openweathermap.org/data/2.5/forecast",
        params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"},
        timeout=5,
    ).json()
    return {"current": current, "forecast": forecast, "alerts": []}


def _upsert_cache(district, state, data, existing):
    if existing:
        existing.current_data  = data["current"]
        existing.forecast_data = data["forecast"]
        existing.alerts_data   = data.get("alerts")
        existing.fetched_at    = datetime.now(timezone.utc)
        db.session.commit()
        return existing
    record = WeatherCache(
        district=district, state=state,
        current_data=data["current"],
        forecast_data=data["forecast"],
        alerts_data=data.get("alerts"),
    )
    db.session.add(record)
    db.session.commit()
    return record


def _format_response(cache: WeatherCache) -> dict:
    return {
        "district":    cache.district,
        "state":       cache.state,
        "current":     cache.current_data,
        "forecast":    cache.forecast_data,
        "alerts":      cache.alerts_data or [],
        "fetched_at":  cache.fetched_at.isoformat(),
        "cached":      True,
    }


def _mock_weather(district: str) -> dict:
    """Fallback mock data when API key is not configured."""
    return {
        "district": district, "cached": False,
        "current":  {"temp": 28, "feels_like": 31, "description": "Partly Cloudy",
                     "humidity": 78, "wind_speed": 14, "icon": "02d"},
        "forecast": [], "alerts": [],
    }
