"""SQLAlchemy models mirroring the existing SQLite schema.

These map onto tables that db.py already creates via sqlite3. They are
for ORM reads and writes and are not used to create or migrate the
tables, so defaults and collation stay defined at the table level.
"""

from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, nullable=False, unique=True)
    username = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    created_at = db.Column(
        db.String, nullable=False,
        server_default=db.func.current_timestamp(),
    )
    role = db.Column(db.String, nullable=False, server_default="user")

    recipes = db.relationship("Recipe", back_populates="owner")


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False)
    is_public = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    prep_time_minutes = db.Column(db.Integer, nullable=True)

    owner = db.relationship("User", back_populates="recipes")
