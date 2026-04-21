"""MatsyaLink -- market API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

market_bp = Blueprint("market", __name__)


@market_bp.get("/")
def index():
    return success_response(message="market module routes -- coming soon.", data=[])
