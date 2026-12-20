"""Users service application factory."""

from flask import Flask

from .config import Config
from .extensions import db, migrate


def create_app(config_object=Config):
    """Build the users-service Flask app with its own config, db, migrations."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    db.init_app(app)
    migrate.init_app(app, db)
    from . import models  # noqa: F401  (import so migrations see the User model)
    return app


app = create_app()
