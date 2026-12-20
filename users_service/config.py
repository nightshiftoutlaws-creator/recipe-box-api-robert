"""Configuration for the standalone users service."""

import os


class Config:
    """Users service settings: own DB, shared JWT secret + internal token."""

    DEBUG = os.environ.get("USERS_DEBUG", "").lower() in ("1", "true", "yes", "on")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATABASE = os.environ.get("USERS_DATABASE_PATH", "users.db")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.abspath(DATABASE)
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN")
    PORT = int(os.environ.get("USERS_PORT", "5001"))
