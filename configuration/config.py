import os
import secrets
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Application configuration loaded from environment variables."""

    FLASK_ENV = os.environ.get("FLASK_ENV", "production").strip().lower()
    IS_RENDER = bool(os.environ.get("RENDER"))
    IS_PRODUCTION = FLASK_ENV == "production" or IS_RENDER

    # Never enable debug mode in production
    DEBUG = (
        not IS_PRODUCTION
        and os.environ.get("FLASK_DEBUG", "False").strip().lower() in ("true", "1", "yes")
    )

    # Secret key must be provided via environment in production
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    PORT = int(os.environ.get("PORT", 5000))

    # Database
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH", os.path.join(BASE_DIR, "database", "skillbridge.db")
    )

    # Gemini API (server-side only, never exposed to frontend)
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()

    # Request & Session security
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = IS_PRODUCTION
    PERMANENT_SESSION_LIFETIME = 86400 * 7  # 7 days
