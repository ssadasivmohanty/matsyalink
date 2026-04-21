"""MatsyaLink -- community API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

community_bp = Blueprint("community", __name__)


@community_bp.get("/")
def index():
    return success_response(message="community module routes -- coming soon.", data=[])
