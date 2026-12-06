"""Authentication routes: register, login, and current-user profile.

Routes do HTTP only: parse the request, call the service, and turn the
service result into a Flask response. All rules and DB access live in
auth_service and auth_data.
"""

from flask import Blueprint, current_app, g, jsonify, request

from . import auth_service, require_auth
from .extensions import limiter

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
@limiter.limit(lambda: current_app.config["AUTH_RATELIMIT"])
def register():
    result = auth_service.register_user(request.get_json(silent=True))
    if not result["ok"]:
        return jsonify({"error": result["error"]}), result["code"]
    return jsonify(result["user"]), result["code"]


@auth_bp.post("/login")
@limiter.limit(lambda: current_app.config["AUTH_RATELIMIT"])
def login():
    result = auth_service.login_user(request.get_json(silent=True))
    if not result["ok"]:
        return jsonify({"error": result["error"]}), result["code"]
    return jsonify(result["payload"]), result["code"]


@auth_bp.get("/me")
@require_auth
def me():
    result = auth_service.get_current_user(g.current_user_id)
    if not result["ok"]:
        return jsonify({"error": result["error"]}), result["code"]
    return jsonify(result["user"]), result["code"]
