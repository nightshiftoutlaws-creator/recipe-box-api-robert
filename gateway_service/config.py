"""Config for the gateway service."""

import os


class Config:
    """Gateway settings: downstream service URLs + shared internal token."""

    DEBUG = os.environ.get("GATEWAY_DEBUG", "").lower() in ("1", "true", "yes", "on")
    USERS_SERVICE_URL = os.environ.get("USERS_SERVICE_URL", "http://127.0.0.1:5001")
    RECIPES_SERVICE_URL = os.environ.get("RECIPES_SERVICE_URL", "http://127.0.0.1:5002")
    INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN")
    PORT = int(os.environ.get("GATEWAY_PORT", "5000"))
