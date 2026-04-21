"""
MatsyaLink — Standardised API Response Helpers
All API responses follow a consistent JSON envelope structure.

Success:  { "success": true,  "data": {...},  "message": "...", "meta": {...} }
Error:    { "success": false, "error": "...", "code": 400 }
"""

from flask import jsonify


def success_response(data=None, message="Success", status_code=200, meta=None):
    payload = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    if meta:
        payload["meta"] = meta
    return jsonify(payload), status_code


def created_response(data=None, message="Resource created successfully"):
    return success_response(data=data, message=message, status_code=201)


def error_response(message="An error occurred", status_code=400, errors=None):
    payload = {"success": False, "error": message, "code": status_code}
    if errors:
        payload["errors"] = errors
    return jsonify(payload), status_code


def paginated_response(items, total, page, per_page, message="Success"):
    meta = {
        "total":       total,
        "page":        page,
        "per_page":    per_page,
        "total_pages": (total + per_page - 1) // per_page,
        "has_next":    (page * per_page) < total,
        "has_prev":    page > 1,
    }
    return success_response(data=items, message=message, meta=meta)
