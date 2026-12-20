"""Recipes service auth: service token, user JWT, ownership."""

import hmac

import jwt
from flask import abort, current_app, g, request


def check_internal_service_token_or_403():
    """Reject callers that are not an approved internal service (403)."""
    sent = request.headers.get("X-Internal-Service-Token", "")
    expected = current_app.config.get("INTERNAL_SERVICE_TOKEN")
    if not expected or not hmac.compare_digest(sent, expected):
        abort(403, description="internal service token required")


def verify_jwt_or_401():
    """Verify the user JWT and populate g; reject if missing/invalid (401)."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        abort(401, description="authentication required")
    token = header.split(" ", 1)[1]
    try:
        claims = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=[current_app.config["JWT_ALGORITHM"]],
        )
    except jwt.PyJWTError:
        abort(401, description="invalid or expired token")
    g.current_user_id = int(claims["sub"])
    g.current_role = claims.get("role", "user")
    return g.current_user_id


def require_recipe_owner_or_403(recipe):
    """Allow only the owner (by id) or an admin to modify the recipe."""
    if g.current_role == "admin":
        return
    if recipe.owner_id is None or recipe.owner_id != g.current_user_id:
        abort(403, description="you do not own this recipe")
