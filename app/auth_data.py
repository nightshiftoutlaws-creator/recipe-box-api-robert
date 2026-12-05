"""Data-access helpers for users.

Writes go through the ORM session; the read helpers still use the
sqlite3 connection for now.
"""

from sqlalchemy.exc import IntegrityError

from . import get_db
from .extensions import db
from .models import User


class DuplicateUserError(Exception):
    """Raised when a user violates a uniqueness constraint."""


def create_user(email, username, password_hash):
    """Insert a user through the ORM session and return the stored row."""
    user = User(email=email, username=username, password_hash=password_hash)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise DuplicateUserError() from exc
    return user


def get_user_by_identifier(identifier):
    return get_db().execute(
        "SELECT * FROM users WHERE username = ? OR email = ?",
        (identifier, identifier),
    ).fetchone()


def get_user_by_id(user_id):
    return get_db().execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
