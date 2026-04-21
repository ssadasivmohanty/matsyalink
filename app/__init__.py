"""
MatsyaLink — Application Factory
Creates and configures the Flask application.
Using the Application Factory pattern to support multiple
environments (dev / test / prod) and avoid circular imports.
"""

from flask import Flask
from flasgger import Swagger

from app.config import get_config
from app.extensions import db, migrate, jwt, socketio, cors, cache


def create_app(config_class=None) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config_class: Optional config class override (used in testing).

    Returns:
        Configured Flask app instance.
    """
    app = Flask(__name__)

    # ── Load Config ───────────────────────────────────────────────
    cfg = config_class or get_config()
    app.config.from_object(cfg)

    # ── Init Extensions ───────────────────────────────────────────
    _init_extensions(app)

    # ── Register Blueprints ───────────────────────────────────────
    _register_blueprints(app)

    # ── Register Error Handlers ───────────────────────────────────
    _register_error_handlers(app)

    # ── Register JWT Callbacks ────────────────────────────────────
    _register_jwt_callbacks(app)

    # ── Setup Swagger Docs ────────────────────────────────────────
    _setup_swagger(app)

    # ── Register SocketIO Events ──────────────────────────────────
    _register_socket_events(app)

    # ── Shell Context ─────────────────────────────────────────────
    @app.shell_context_processor
    def make_shell_context():
        from app.models.user import User, UserProfile, GovtOfficial
        return {"db": db, "User": User, "UserProfile": UserProfile}

    @app.route("/health")
    def health():
        return {"status": "ok", "service": "MatsyaLink API", "version": app.config["API_VERSION"]}

    return app


def _init_extensions(app: Flask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    cache.init_app(app)
    socketio.init_app(app, message_queue=app.config.get("SOCKETIO_MESSAGE_QUEUE"))


def _register_blueprints(app: Flask) -> None:
    base = f"/api/{app.config['API_VERSION']}"

    from app.api.v1.auth.routes      import auth_bp
    from app.api.v1.weather.routes   import weather_bp
    from app.api.v1.market.routes    import market_bp
    from app.api.v1.schemes.routes   import schemes_bp
    from app.api.v1.learning.routes  import learning_bp
    from app.api.v1.community.routes import community_bp
    from app.api.v1.facilities.routes import facilities_bp
    from app.api.v1.admin.routes     import admin_bp

    app.register_blueprint(auth_bp,       url_prefix=f"{base}/auth")
    app.register_blueprint(weather_bp,    url_prefix=f"{base}/weather")
    app.register_blueprint(market_bp,     url_prefix=f"{base}/market")
    app.register_blueprint(schemes_bp,    url_prefix=f"{base}/schemes")
    app.register_blueprint(learning_bp,   url_prefix=f"{base}/learning")
    app.register_blueprint(community_bp,  url_prefix=f"{base}/community")
    app.register_blueprint(facilities_bp, url_prefix=f"{base}/facilities")
    app.register_blueprint(admin_bp,      url_prefix=f"{base}/admin")


def _register_error_handlers(app: Flask) -> None:
    from app.utils.responses import error_response

    @app.errorhandler(400)
    def bad_request(e):
        return error_response(str(e), 400)

    @app.errorhandler(401)
    def unauthorized(e):
        return error_response("Authentication required.", 401)

    @app.errorhandler(403)
    def forbidden(e):
        return error_response("You do not have permission to access this resource.", 403)

    @app.errorhandler(404)
    def not_found(e):
        return error_response("The requested resource was not found.", 404)

    @app.errorhandler(422)
    def unprocessable(e):
        return error_response("Validation failed. Check your request body.", 422)

    @app.errorhandler(429)
    def rate_limited(e):
        return error_response("Too many requests. Please slow down.", 429)

    @app.errorhandler(500)
    def internal_error(e):
        app.logger.error(f"Internal error: {e}")
        return error_response("An internal server error occurred.", 500)


def _register_jwt_callbacks(app: Flask) -> None:
    from app.utils.responses import error_response
    from app.extensions import jwt

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        return error_response("Token has expired. Please log in again.", 401)

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return error_response("Invalid token. Please log in again.", 401)

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return error_response("Authorization token is missing.", 401)

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_data):
        return error_response("Token has been revoked. Please log in again.", 401)


def _setup_swagger(app: Flask) -> None:
    swagger_config = {
        "headers": [],
        "specs": [{
            "endpoint": "apispec",
            "route": "/api/docs/spec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }],
        "static_url_path": "/api/docs/static",
        "swagger_ui": True,
        "specs_route": "/api/docs/",
    }
    swagger_template = {
        "info": {
            "title": "MatsyaLink API",
            "description": "REST API for the MatsyaLink Fishermen & Fishery Platform",
            "version": "1.0.0",
            "contact": {"email": "dev@matsyalink.in"},
        },
        "securityDefinitions": {
            "BearerAuth": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Enter: Bearer <your_access_token>",
            }
        },
        "security": [{"BearerAuth": []}],
        "consumes": ["application/json"],
        "produces": ["application/json"],
    }
    Swagger(app, config=swagger_config, template=swagger_template)


def _register_socket_events(app: Flask) -> None:
    with app.app_context():
        from app.sockets import events  # noqa: F401 — registers handlers
