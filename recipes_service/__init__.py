"""Recipes service application factory."""

import os

from dotenv import load_dotenv
from flask import Flask

load_dotenv(
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"
    )
)

from .config import Config  # noqa: E402
from .extensions import db, migrate  # noqa: E402


def create_app(config_object=Config):
    """Build the recipes-service app with its own config, db, migrations."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    db.init_app(app)
    migrate.init_app(app, db)
    from . import models  # noqa: F401
    from .routes import recipes_bp
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    return app


app = create_app()
