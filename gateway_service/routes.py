"""Gateway routes."""

import asyncio

import httpx
from flask import Blueprint, current_app, jsonify, request

gateway_bp = Blueprint("gateway", __name__)


@gateway_bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "gateway"})


@gateway_bp.post("/login")
def login():
    """Dumb pass-through: forward the login to users and relay its response."""
    users_url = current_app.config["USERS_SERVICE_URL"] + "/login"
    resp = httpx.post(users_url, json=request.get_json(silent=True))
    return (
        resp.content,
        resp.status_code,
        {"Content-Type": resp.headers.get("content-type", "application/json")},
    )


def _unpack(result):
    """Turn a gather result into (data_or_None, error_tag_or_None)."""
    if isinstance(result, (asyncio.TimeoutError, httpx.TimeoutException)):
        return None, "timed_out"
    if isinstance(result, Exception):
        return None, "connection_error"
    if result.status_code >= 400:
        return None, "error_%d" % result.status_code
    return result.json(), None


@gateway_bp.get("/me/recipes")
async def me_recipes():
    """Compose user profile + recipes concurrently, with per-call timeouts.

    One slow or failed dependency becomes a null slot + an errors entry and
    flips completeness to partial, instead of failing the whole response.
    """
    headers = {
        "Authorization": request.headers.get("Authorization", ""),
        "X-Internal-Service-Token": current_app.config["INTERNAL_SERVICE_TOKEN"],
    }
    users_url = current_app.config["USERS_SERVICE_URL"] + "/me"
    recipes_url = current_app.config["RECIPES_SERVICE_URL"] + "/recipes/mine"
    async with httpx.AsyncClient(timeout=2.0) as client:
        results = await asyncio.gather(
            client.get(users_url, headers=headers),
            client.get(recipes_url, headers=headers),
            return_exceptions=True,
        )
    user, user_err = _unpack(results[0])
    recipes, recipes_err = _unpack(results[1])
    errors = {}
    if user_err:
        errors["user"] = user_err
    if recipes_err:
        errors["recipes"] = recipes_err
    return jsonify({
        "completeness": "complete" if not errors else "partial",
        "user": user,
        "recipes": recipes,
        "errors": errors,
    })
