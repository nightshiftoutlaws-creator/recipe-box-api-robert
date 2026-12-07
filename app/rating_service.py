"""Rating service: business rules for recipe ratings."""

from . import rating_data


def get_rating_summary(recipe_id):
    """Return the average (2 decimals, or None) and count for a recipe."""
    average, count = rating_data.get_rating_aggregate(recipe_id)
    return {
        "recipe_id": recipe_id,
        "average": round(average, 2) if average is not None else None,
        "count": count,
    }


def _rating_to_dict(rating):
    return {
        "id": rating.id,
        "recipe_id": rating.recipe_id,
        "user_id": rating.user_id,
        "stars": rating.stars,
        "created_at": rating.created_at,
    }


def submit_rating(user_id, recipe_id, data):
    """Validate and upsert a rating. Returns a result dict."""
    if not isinstance(data, dict):
        return {"ok": False, "error": "a JSON body is required", "code": 400}
    stars = data.get("stars")
    if (
        not isinstance(stars, int)
        or isinstance(stars, bool)
        or not 1 <= stars <= 5
    ):
        return {
            "ok": False,
            "error": "stars must be an integer from 1 to 5",
            "code": 400,
        }
    rating, created = rating_data.upsert_rating(user_id, recipe_id, stars)
    return {
        "ok": True,
        "rating": _rating_to_dict(rating),
        "created": created,
    }
