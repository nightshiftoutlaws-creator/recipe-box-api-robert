"""Config for the recipes service."""

import os


class Config:
    """Recipes service settings: own DB, shared JWT secret, internal token."""

    DEBUG = os.environ.get("RECIPES_DEBUG", "").lower() in ("1", "true", "yes", "on")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATABASE = os.environ.get("RECIPES_DATABASE_PATH", "recipes_svc.db")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.abspath(DATABASE)
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN")
    PORT = int(os.environ.get("RECIPES_PORT", "5002"))
