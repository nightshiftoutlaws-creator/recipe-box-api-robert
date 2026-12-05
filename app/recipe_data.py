"""Data-access helpers for recipes, backed by the SQLAlchemy ORM."""

from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import Recipe


class DuplicateRecipeError(Exception):
    """Raised when a recipe violates a uniqueness constraint."""


def insert_recipe(title, ingredients, instructions, is_public, user_id):
    """Insert a recipe through the ORM session and return the stored row."""
    recipe = Recipe(
        title=title,
        ingredients=ingredients,
        instructions=instructions,
        is_public=is_public,
        user_id=user_id,
    )
    db.session.add(recipe)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise DuplicateRecipeError() from exc
    return recipe


def get_recipe_by_id(recipe_id):
    """Return the Recipe with this id, or None."""
    return Recipe.query.filter_by(id=recipe_id).first()
