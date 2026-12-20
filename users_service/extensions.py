"""Shared extension instances for the users service."""

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
# No global default; the limit is attached per-endpoint (matches the monolith).
limiter = Limiter(key_func=get_remote_address, default_limits=[])
