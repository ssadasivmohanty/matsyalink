"""MatsyaLink -- weather API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

weather_bp = Blueprint("weather", __name__)


@weather_bp.get("/")
def index():
    return success_response(message="weather module routes -- coming soon.", data=[])
