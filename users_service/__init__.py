"""Users service application factory."""

import os

from dotenv import load_dotenv
from flask import Flask

load_dotenv(
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"
    )
)

from .config import Config  # noqa: E402
from .extensions import db, limiter, migrate  # noqa: E402


def create_app(config_object=Config):
    """Build the users-service app with config, db, migrations, routes."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    db.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)
    from . import models  # noqa: F401
    from .routes import auth_bp
    app.register_blueprint(auth_bp)
    return app


app = create_app()
