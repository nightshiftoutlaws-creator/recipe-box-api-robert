"""Configuration for the standalone users service."""

import os


class Config:
    """Settings for the users service (its own DB, secret, and port)."""

    DEBUG = os.environ.get("USERS_DEBUG", "").lower() in ("1", "true", "yes", "on")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATABASE = os.environ.get("USERS_DATABASE_PATH", "users.db")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.abspath(DATABASE)
    JWT_SECRET = os.environ.get("JWT_SECRET", "dev-shared-secret-change-me")
    PORT = int(os.environ.get("USERS_PORT", "5001"))
