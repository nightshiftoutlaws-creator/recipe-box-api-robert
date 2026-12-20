"""Gateway service application factory."""

import os

from dotenv import load_dotenv
from flask import Flask

load_dotenv(
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"
    )
)

from .config import Config  # noqa: E402


def create_app(config_object=Config):
    """Build the stateless gateway app (no DB)."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    from .routes import gateway_bp
    app.register_blueprint(gateway_bp)
    return app


app = create_app()
