"""MatsyaLink -- facilities API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

facilities_bp = Blueprint("facilities", __name__)


@facilities_bp.get("/")
def index():
    return success_response(message="facilities module routes -- coming soon.", data=[])
