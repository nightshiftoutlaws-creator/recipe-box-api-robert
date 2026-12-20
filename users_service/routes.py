"""Users service routes."""

from flask import Blueprint, g, jsonify

from .auth import check_internal_service_token_or_403, verify_jwt_or_401

auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/me")
def me():
    """Return the verified caller identity (internal token + user JWT required).

    Minimal: echoes the verified token claims. A fuller version would hydrate
    the profile from the users table.
    """
    check_internal_service_token_or_403()
    verify_jwt_or_401()
    return jsonify({
        "user_id": g.current_user_id,
        "username": g.current_username,
        "role": g.current_role,
    })
