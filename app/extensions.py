"""Flask extension objects.

Each extension is created unbound at module level and attached to a
specific app inside create_app via its init_app(app) method.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
