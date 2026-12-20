"""Users service routes: register, login, me."""

from flask import Blueprint, g, jsonify, request

from auth_utils import create_access_token, hash_password, verify_password

from .auth import check_internal_service_token_or_403, verify_jwt_or_401
from .extensions import db, limiter
from .models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    username = data.get("username")
    password = data.get("password")
    if not email or not username or not password:
        return jsonify({"error": "email, username and password are required"}), 400
    existing = User.query.filter(
        (User.email == email) | (User.username == username)
    ).first()
    if existing is not None:
        return jsonify({"error": "email or username already registered"}), 409
    user = User(
        email=email,
        username=username,
        password_hash=hash_password(password),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({"id": user.id, "username": user.username, "email": user.email}), 201


@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}
    identifier = data.get("username") or data.get("email")
    password = data.get("password")
    if not identifier or not password:
        return jsonify({"error": "username/email and password are required"}), 400
    user = User.query.filter(
        (User.username == identifier) | (User.email == identifier)
    ).first()
    if user is None or not verify_password(user.password_hash, password):
        return jsonify({"error": "invalid credentials"}), 401
    token = create_access_token(user.id, user.username, user.role)
    return jsonify({"access_token": token, "token_type": "Bearer"})


@auth_bp.get("/me")
def me():
    """Protected profile read: internal service token + user JWT required."""
    check_internal_service_token_or_403()
    verify_jwt_or_401()
    return jsonify({
        "user_id": g.current_user_id,
        "username": g.current_username,
        "role": g.current_role,
    })
