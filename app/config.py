"""
MatsyaLink — Application Configuration
Loads settings from environment variables via python-dotenv.
All sensitive values must live in .env — never hardcoded here.
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    """Shared settings across all environments."""

    # ── App ──────────────────────────────────────────────────────
    APP_NAME         = os.getenv("APP_NAME", "MatsyaLink API")
    API_VERSION      = os.getenv("API_VERSION", "v1")
    SECRET_KEY       = os.getenv("SECRET_KEY", "dev-secret-key-CHANGE-IN-PROD")
    TESTING          = False
    DEBUG            = False

    # ── Database ─────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI      = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS    = {
        "pool_pre_ping": True,     # Recycle stale connections
        "pool_recycle": 300,       # Recycle every 5 minutes
        "pool_size": 10,
        "max_overflow": 20,
    }

    # ── JWT ───────────────────────────────────────────────────────
    JWT_SECRET_KEY               = os.getenv("JWT_SECRET_KEY", "jwt-secret-CHANGE-IN-PROD")
    JWT_ACCESS_TOKEN_EXPIRES     = timedelta(seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 900)))
    JWT_REFRESH_TOKEN_EXPIRES    = timedelta(seconds=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", 604800)))
    JWT_TOKEN_LOCATION           = ["headers"]
    JWT_HEADER_NAME              = "Authorization"
    JWT_HEADER_TYPE              = "Bearer"
    JWT_ERROR_MESSAGE_KEY        = "error"

    # ── Redis ─────────────────────────────────────────────────────
    REDIS_URL                    = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_TYPE                   = "RedisCache"
    CACHE_REDIS_URL              = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_DEFAULT_TIMEOUT        = 300

    # ── Celery ────────────────────────────────────────────────────
    CELERY_BROKER_URL            = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1")
    CELERY_RESULT_BACKEND        = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")
    CELERY_TASK_SERIALIZER       = "json"
    CELERY_RESULT_SERIALIZER     = "json"
    CELERY_ACCEPT_CONTENT        = ["json"]
    CELERY_TIMEZONE              = "Asia/Kolkata"

    # ── CORS ──────────────────────────────────────────────────────
    CORS_ORIGINS                 = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

    # ── OTP ───────────────────────────────────────────────────────
    MSG91_API_KEY                = os.getenv("MSG91_API_KEY")
    MSG91_TEMPLATE_ID            = os.getenv("MSG91_TEMPLATE_ID")
    MSG91_SENDER_ID              = os.getenv("MSG91_SENDER_ID", "MATSYA")
    OTP_EXPIRY_SECONDS           = int(os.getenv("OTP_EXPIRY_SECONDS", 300))
    OTP_MAX_ATTEMPTS             = int(os.getenv("OTP_MAX_ATTEMPTS", 3))
    OTP_RATE_LIMIT_WINDOW        = int(os.getenv("OTP_RATE_LIMIT_WINDOW", 900))

    # ── Weather ───────────────────────────────────────────────────
    OPENWEATHER_API_KEY          = os.getenv("OPENWEATHER_API_KEY")
    WEATHER_CACHE_TTL            = int(os.getenv("WEATHER_CACHE_TTL", 1800))

    # ── File Storage (Cloudflare R2) ──────────────────────────────
    R2_ACCOUNT_ID                = os.getenv("R2_ACCOUNT_ID")
    R2_ACCESS_KEY_ID             = os.getenv("R2_ACCESS_KEY_ID")
    R2_SECRET_ACCESS_KEY         = os.getenv("R2_SECRET_ACCESS_KEY")
    R2_BUCKET_NAME               = os.getenv("R2_BUCKET_NAME", "matsyalink-uploads")
    R2_PUBLIC_URL                = os.getenv("R2_PUBLIC_URL", "")

    # ── Pagination ────────────────────────────────────────────────
    DEFAULT_PAGE_SIZE            = int(os.getenv("DEFAULT_PAGE_SIZE", 20))
    MAX_PAGE_SIZE                = int(os.getenv("MAX_PAGE_SIZE", 100))

    # ── SocketIO ──────────────────────────────────────────────────
    SOCKETIO_MESSAGE_QUEUE       = os.getenv("REDIS_URL", "redis://localhost:6379/0")


class DevelopmentConfig(BaseConfig):
    DEBUG  = True
    SQLALCHEMY_ECHO = False    # Set True to log all SQL queries during dev


class TestingConfig(BaseConfig):
    TESTING  = True
    DEBUG    = True
    SQLALCHEMY_DATABASE_URI    = os.getenv("DATABASE_URL_TEST", "sqlite:///:memory:")
    JWT_ACCESS_TOKEN_EXPIRES   = timedelta(seconds=60)
    CACHE_TYPE                 = "SimpleCache"
    CELERY_TASK_ALWAYS_EAGER   = True    # Run tasks synchronously in tests
    WTF_CSRF_ENABLED           = False


class ProductionConfig(BaseConfig):
    DEBUG  = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        **BaseConfig.SQLALCHEMY_ENGINE_OPTIONS,
        "pool_size": 20,
        "max_overflow": 40,
    }


# ── Config Map ───────────────────────────────────────────────────────
config_map = {
    "development": DevelopmentConfig,
    "testing":     TestingConfig,
    "production":  ProductionConfig,
}


def get_config() -> type:
    env = os.getenv("FLASK_ENV", "development")
    return config_map.get(env, DevelopmentConfig)
