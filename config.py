"""Environment configuration for the Recipe Box API.

A base Config holds the settings shared everywhere. Each environment is a
subclass that only overrides what actually changes.
"""


class Config:
    """Settings shared across every environment."""

    DEBUG = False
    DATABASE = "recipes.db"


class DevelopmentConfig(Config):
    """Local development: debugger on, its own scratch database."""

    DEBUG = True
    DATABASE = "recipes.dev.db"


class TestingConfig(Config):
    """Automated tests: throwaway database, no interactive debugger."""

    DEBUG = False
    DATABASE = "recipes.test.db"


class ProductionConfig(Config):
    """Production: real data, debugger off."""

    DEBUG = False
    DATABASE = "recipes.db"
