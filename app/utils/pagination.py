"""MatsyaLink — Pagination Helpers"""

from flask import request, current_app


def get_pagination_params():
    """Extract and validate page/per_page from request query string."""
    try:
        page     = max(1, int(request.args.get("page", 1)))
        per_page = min(
            int(request.args.get("per_page", current_app.config["DEFAULT_PAGE_SIZE"])),
            current_app.config["MAX_PAGE_SIZE"]
        )
    except (ValueError, TypeError):
        page, per_page = 1, 20
    return page, per_page


def paginate_query(query, page, per_page):
    """Apply LIMIT/OFFSET to a SQLAlchemy query and return (items, total)."""
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, total
