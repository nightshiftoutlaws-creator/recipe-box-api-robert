"""Data layer for users: raw SQL and DB access only."""

import sqlite3

from . import get_db


class DuplicateUserError(Exception):
    """Raised when a user violates a uniqueness constraint."""


def create_user(email, username, password_hash):
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (email, username, password_hash)"
            " VALUES (?, ?, ?)",
            (email, username, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        raise DuplicateUserError() from exc
    return db.execute(
        "SELECT * FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()


def get_user_by_identifier(identifier):
    return get_db().execute(
        "SELECT * FROM users WHERE username = ? OR email = ?",
        (identifier, identifier),
    ).fetchone()


def get_user_by_id(user_id):
    return get_db().execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
