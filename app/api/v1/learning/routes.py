"""MatsyaLink -- learning API Routes (scaffold -- implementation next phase)"""

from flask import Blueprint
from app.utils.responses import success_response

learning_bp = Blueprint("learning", __name__)


@learning_bp.get("/")
def index():
    return success_response(message="learning module routes -- coming soon.", data=[])
