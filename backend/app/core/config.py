import os


class Settings:
    """Settings read from environment variables, with safe local defaults.

    MONGO_URI: set this to your MongoDB Atlas connection string in production.
    When unset (e.g. in tests), the app falls back to an in-memory mongomock
    client so the test suite needs no real database.
    """

    MONGO_URI: str = os.environ.get("MONGO_URI", "")
    MONGO_DB_NAME: str = os.environ.get("MONGO_DB_NAME", "weed_record_manager")

    JWT_SECRET: str = os.environ.get("JWT_SECRET", "dev-secret-change-me")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = int(os.environ.get("JWT_EXPIRE_MINUTES", "60"))

    UPLOAD_DIR: str = os.environ.get("UPLOAD_DIR", "uploads")
    MAX_UPLOAD_BYTES: int = 20 * 1024 * 1024  # 20 MB, per FYP-23

    # FYP-31 / FYP-13 (re-engineering task FYP-33): AI provider adapter settings.
    AI_PROVIDER: str = os.environ.get("AI_PROVIDER", "gemini")
    GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
    CLAUDE_API_KEY: str = os.environ.get("CLAUDE_API_KEY", "")

    # FYP-32: page size for the observations list.
    OBSERVATIONS_PAGE_SIZE: int = int(os.environ.get("OBSERVATIONS_PAGE_SIZE", "20"))


settings = Settings()
