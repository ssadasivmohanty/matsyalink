"""MatsyaLink -- admin API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/")
def index():
    return success_response(message="admin module routes -- coming soon.", data=[])
