"""Data-access helpers for recipes. Owns the SQL and sqlite3 specifics."""

import sqlite3

from . import get_db
from .models import Recipe


class DuplicateRecipeError(Exception):
    """Raised when a recipe violates a uniqueness constraint."""


def insert_recipe(title, ingredients, instructions, is_public, user_id):
    """Insert a recipe and return the stored row."""
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes"
            " (title, ingredients, instructions, is_public, user_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (title, ingredients, instructions, is_public, user_id),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        raise DuplicateRecipeError() from exc
    return db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()


def get_recipe_by_id(recipe_id):
    """Return the Recipe with this id, or None."""
    return Recipe.query.filter_by(id=recipe_id).first()
