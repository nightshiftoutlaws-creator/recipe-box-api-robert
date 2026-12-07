"""Rating data access: ORM aggregate queries for recipe ratings."""

from sqlalchemy import func

from .extensions import db
from .models import Rating


def get_rating_aggregate(recipe_id):
    """Return (average, count) of stars for one recipe.

    average is a float, or None when the recipe has no ratings yet.
    """
    average, count = (
        db.session.query(func.avg(Rating.stars), func.count(Rating.id))
        .filter(Rating.recipe_id == recipe_id)
        .one()
    )
    return average, count


def get_user_rating(user_id, recipe_id):
    """Return the caller's rating for a recipe, or None."""
    return Rating.query.filter_by(
        user_id=user_id, recipe_id=recipe_id
    ).first()


def upsert_rating(user_id, recipe_id, stars):
    """Insert the user's rating, or update it if one exists.

    Returns (rating, created) where created is True on insert.
    """
    rating = get_user_rating(user_id, recipe_id)
    created = rating is None
    if created:
        rating = Rating(
            user_id=user_id, recipe_id=recipe_id, stars=stars
        )
        db.session.add(rating)
    else:
        rating.stars = stars
    db.session.commit()
    return rating, created
