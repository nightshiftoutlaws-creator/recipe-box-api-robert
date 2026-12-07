"""Recipe routes: list, detail, create, update, delete."""

from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from . import (
    optional_auth,
    rating_service,
    recipe_data,
    recipe_service,
    recipe_to_dict,
    require_auth,
    require_recipe_access,
)
from .extensions import cache, db

recipes_bp = Blueprint("recipes", __name__)


def _recipes_cache_version():
    return cache.get("recipes_list_version") or 1


def _recipes_cache_key(user_id):
    uid = user_id if user_id is not None else "anon"
    return "recipes_list:%d:%s" % (_recipes_cache_version(), uid)


def _invalidate_recipes_cache():
    cache.set("recipes_list_version", _recipes_cache_version() + 1)


def _rating_cache_version(recipe_id):
    return cache.get("recipe_rating_version:%d" % recipe_id) or 1


def _rating_cache_key(recipe_id):
    return "recipe_rating:%d:%d" % (
        _rating_cache_version(recipe_id), recipe_id
    )


def _invalidate_rating_cache(recipe_id):
    key = "recipe_rating_version:%d" % recipe_id
    cache.set(key, _rating_cache_version(recipe_id) + 1)


@recipes_bp.get("")
@optional_auth
def list_recipes():
    key = _recipes_cache_key(g.current_user_id)
    payload = cache.get(key)
    if payload is None:
        recipes = recipe_service.list_recipes(g.current_user_id)
        payload = [recipe_to_dict(r) for r in recipes]
        cache.set(key, payload, timeout=30)
    return jsonify(payload)


@recipes_bp.post("")
@require_auth
def create_recipe():
    result = recipe_service.create_recipe(
        request.get_json(silent=True), g.current_user_id
    )
    if not result["ok"]:
        return jsonify({"error": result["error"]}), result["code"]
    _invalidate_recipes_cache()
    return jsonify(result["recipe"]), 201


@recipes_bp.get("/<int:recipe_id>")
@optional_auth
def get_recipe(recipe_id):
    result = recipe_service.get_recipe(recipe_id, g.current_user_id)
    if not result["ok"]:
        return jsonify({"error": result["error"]}), result["code"]
    return jsonify(result["recipe"])


@recipes_bp.get("/<int:recipe_id>/rating")
@require_auth
def get_recipe_rating(recipe_id):
    access = recipe_service.get_recipe(recipe_id, g.current_user_id)
    if not access["ok"]:
        return jsonify({"error": access["error"]}), access["code"]
    key = _rating_cache_key(recipe_id)
    payload = cache.get(key)
    if payload is None:
        payload = rating_service.get_rating_summary(recipe_id)
        cache.set(key, payload, timeout=30)
    return jsonify(payload)


@recipes_bp.post("/<int:recipe_id>/ratings")
@require_auth
def create_recipe_rating(recipe_id):
    access = recipe_service.get_recipe(recipe_id, g.current_user_id)
    if not access["ok"]:
        return jsonify({"error": access["error"]}), access["code"]
    result = rating_service.submit_rating(
        g.current_user_id, recipe_id, request.get_json(silent=True)
    )
    if not result["ok"]:
        return jsonify({"error": result["error"]}), result["code"]
    _invalidate_rating_cache(recipe_id)
    status = 201 if result["created"] else 200
    return jsonify(result["rating"]), status


@recipes_bp.patch("/<int:recipe_id>")
@require_auth
@require_recipe_access
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    updates = {}
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            updates[column] = data[column]
    if "is_public" in data:
        updates["is_public"] = 1 if data["is_public"] else 0
    if not updates:
        return jsonify({"error": "nothing to update"}), 400
    recipe = recipe_data.get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    for key, value in updates.items():
        setattr(recipe, key, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(
            {"error": "a recipe with that title already exists"}
        ), 409
    _invalidate_recipes_cache()
    return jsonify(recipe_to_dict(recipe))


@recipes_bp.delete("/<int:recipe_id>")
@require_auth
@require_recipe_access
def delete_recipe(recipe_id):
    recipe = recipe_data.get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    db.session.delete(recipe)
    db.session.commit()
    _invalidate_recipes_cache()
    return "", 204
