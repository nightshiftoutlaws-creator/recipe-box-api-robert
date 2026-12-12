"""Environment configuration for the Recipe Box API.

A base Config holds the settings shared everywhere. Each environment is a
subclass that only overrides what actually changes.
"""

import os


def _require(name):
    """Return a required environment variable or fail loudly at startup."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Required environment variable {name} is not set"
        )
    return value


def _env_bool(name, default=False):
    """Read a boolean from the environment, defaulting to a safe value."""
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _sqlite_uri(path):
    """Build an absolute SQLite URI so SQLAlchemy and the sqlite3 helpers
    read the exact same file. Flask-SQLAlchemy resolves a relative SQLite
    path against the instance folder, which would diverge from the bare
    path db.py opens relative to the project root.
    """
    return f"sqlite:///{os.path.abspath(path)}"


class Config:
    """Settings shared across every environment."""

    DEBUG = False
    DATABASE = "recipes.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CACHE_TYPE = "SimpleCache"
    RATELIMIT_ENABLED = True
    AUTH_RATELIMIT = "5 per minute"
    RATELIMIT_HEADERS_ENABLED = True
    SLOW_SERVICE_URL = os.environ.get("SLOW_SERVICE_URL", "http://127.0.0.1:5001")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE)


class DevelopmentConfig(Config):
    """Local development: debugger on, its own scratch database."""

    DEBUG = _env_bool("DEV_DEBUG", False)
    DATABASE = _require("DEV_DATABASE_PATH")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE)


class TestingConfig(Config):
    """Automated tests: throwaway database, no interactive debugger."""

    DEBUG = _env_bool("TEST_DEBUG", False)
    RATELIMIT_ENABLED = False
    DATABASE = _require("TEST_DATABASE_PATH")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE)


class ProductionConfig(Config):
    """Production: real data, debugger off."""

    DEBUG = _env_bool("PROD_DEBUG", False)
    DATABASE = _require("PROD_DATABASE_PATH")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE)
