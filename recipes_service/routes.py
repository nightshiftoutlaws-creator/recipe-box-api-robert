"""Recipe routes for the recipes service."""

from flask import Blueprint, g, jsonify, request

from .auth import (
    check_internal_service_token_or_403,
    require_recipe_owner_or_403,
    verify_jwt_or_401,
)
from .extensions import db
from .models import Recipe

recipes_bp = Blueprint("recipes", __name__)


def _to_dict(recipe):
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": recipe.is_public,
        "owner_id": recipe.owner_id,
        "prep_time_minutes": recipe.prep_time_minutes,
    }


@recipes_bp.get("/mine")
def my_recipes():
    check_internal_service_token_or_403()
    verify_jwt_or_401()
    rows = Recipe.query.filter_by(owner_id=g.current_user_id).all()
    return jsonify([_to_dict(r) for r in rows])


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(_to_dict(recipe))


@recipes_bp.post("")
def create_recipe():
    check_internal_service_token_or_403()
    verify_jwt_or_401()
    data = request.get_json(silent=True) or {}
    recipe = Recipe(
        title=data.get("title"),
        ingredients=data.get("ingredients"),
        instructions=data.get("instructions"),
        is_public=1 if data.get("is_public") else 0,
        owner_id=g.current_user_id,
        prep_time_minutes=data.get("prep_time_minutes"),
    )
    db.session.add(recipe)
    db.session.commit()
    return jsonify(_to_dict(recipe)), 201


@recipes_bp.patch("/<int:recipe_id>")
def update_recipe(recipe_id):
    check_internal_service_token_or_403()
    verify_jwt_or_401()
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    require_recipe_owner_or_403(recipe)
    data = request.get_json(silent=True) or {}
    for col in ("title", "ingredients", "instructions", "prep_time_minutes"):
        if col in data:
            setattr(recipe, col, data[col])
    if "is_public" in data:
        recipe.is_public = 1 if data["is_public"] else 0
    db.session.commit()
    return jsonify(_to_dict(recipe))
