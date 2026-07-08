"""
Application settings loaded from environment variables.
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "CharityChain AI"
    DEBUG: bool = False
    SECRET_KEY: str = "CHANGE_THIS_SECRET_KEY_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # ── Database ─────────────────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql://charityuser:charitypass@localhost:5432/charitychain"

    # ── CORS ─────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: List[str] = ["*"]

    # ── Firebase ──────────────────────────────────────────────────────────────
    FIREBASE_CREDENTIALS_PATH: str = "firebase-credentials.json"

    # ── Blockchain ────────────────────────────────────────────────────────────
    WEB3_PROVIDER_URL: str = "http://127.0.0.1:8545"  # Hardhat local
    CONTRACT_ADDRESS: str = "0x0000000000000000000000000000000000000000"
    DEPLOYER_PRIVATE_KEY: str = "YOUR_PRIVATE_KEY"

    # ── Google Maps ───────────────────────────────────────────────────────────
    GOOGLE_MAPS_API_KEY: str = "YOUR_GOOGLE_MAPS_API_KEY"

    # ── OTP / SMS ─────────────────────────────────────────────────────────────
    OTP_SECRET: str = "CHANGE_THIS_OTP_SECRET"
    OTP_EXPIRE_MINUTES: int = 10

    # ── File Upload ───────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE_MB: int = 10

    # ── Redis ─────────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379"

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
