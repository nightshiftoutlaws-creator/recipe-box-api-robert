"""Business logic for recipes, independent of HTTP (no request/jsonify)."""

from . import recipe_data, recipe_to_dict
from .models import Recipe


def create_recipe(data, current_user_id):
    """Create a recipe. Returns a result dict the route maps to HTTP."""
    if not data or not data.get("title") or not data.get("ingredients"):
        return {
            "ok": False,
            "error": "title and ingredients are required",
            "code": 400,
        }
    try:
        row = recipe_data.insert_recipe(
            data["title"],
            data["ingredients"],
            data.get("instructions", ""),
            1 if data.get("is_public", True) else 0,
            current_user_id,
        )
    except recipe_data.DuplicateRecipeError:
        return {
            "ok": False,
            "error": "a recipe with that title already exists",
            "code": 409,
        }
    return {"ok": True, "recipe": recipe_to_dict(row)}


def get_recipe(recipe_id, current_user_id):
    """Return a visible recipe as a result dict, or a not-found result."""
    row = recipe_data.get_recipe_by_id(recipe_id)
    if row is None:
        return {"ok": False, "error": "recipe not found", "code": 404}
    if not row.is_public:
        if current_user_id is None or row.user_id != current_user_id:
            return {"ok": False, "error": "recipe not found", "code": 404}
    return {"ok": True, "recipe": recipe_to_dict(row)}


def list_recipes(current_user_id):
    """Return recipes visible to the caller as ORM Recipe objects.

    Public recipes are always visible; a signed-in caller also sees
    their own. Mirrors the previous SELECT ... ORDER BY id exactly.
    """
    query = Recipe.query
    if current_user_id is None:
        query = query.filter(Recipe.is_public == 1)
    else:
        query = query.filter(
            (Recipe.is_public == 1) | (Recipe.user_id == current_user_id)
        )
    return query.order_by(Recipe.id).all()
