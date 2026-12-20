"""User model for the users service (identity + auth only)."""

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
