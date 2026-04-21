"""
MatsyaLink — Flask Extension Instances
All extensions are instantiated here without an app object
and later initialized via app.init_app(app) in create_app().
This pattern (Application Factory) avoids circular imports.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO
from flask_cors import CORS
from flask_caching import Cache

# ── Database ORM ──────────────────────────────────────────────────────
db = SQLAlchemy()

# ── Database Migrations ───────────────────────────────────────────────
migrate = Migrate()

# ── JWT Authentication ────────────────────────────────────────────────
jwt = JWTManager()

# ── WebSocket / Real-time ─────────────────────────────────────────────
socketio = SocketIO(cors_allowed_origins="*", async_mode="eventlet")

# ── Cross-Origin Resource Sharing ─────────────────────────────────────
cors = CORS()

# ── Caching (Redis) ───────────────────────────────────────────────────
cache = Cache()
