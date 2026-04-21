"""MatsyaLink -- schemes API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

schemes_bp = Blueprint("schemes", __name__)


@schemes_bp.get("/")
def index():
    return success_response(message="schemes module routes -- coming soon.", data=[])
