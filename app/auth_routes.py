"""Authentication routes: register and login."""

import sqlite3

from flask import Blueprint, jsonify, request

from auth_utils import create_access_token, hash_password, verify_password

from . import _DUMMY_HASH, get_db, user_to_dict

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    for name in ("email", "username", "password"):
        value = data.get(name)
        if not isinstance(value, str) or not value.strip():
            return jsonify(
                {"error": "email, username and password are required"}
            ), 400
    email = data["email"].strip()
    username = data["username"].strip()
    password = data["password"]
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (email, username, password_hash)"
            " VALUES (?, ?, ?)",
            (email, username, hash_password(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(
            {"error": "account with those details already exists"}
        ), 409
    row = db.execute(
        "SELECT * FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(user_to_dict(row)), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    identifier = data.get("username") or data.get("email")
    password = data.get("password")
    if not isinstance(identifier, str) or not identifier.strip():
        return jsonify({"error": "credentials are required"}), 400
    if not isinstance(password, str) or not password:
        return jsonify({"error": "credentials are required"}), 400
    identifier = identifier.strip()
    row = get_db().execute(
        "SELECT * FROM users WHERE username = ? OR email = ?",
        (identifier, identifier),
    ).fetchone()
    stored_hash = row["password_hash"] if row is not None else _DUMMY_HASH
    matched = verify_password(stored_hash, password)
    if row is None or not matched:
        return jsonify({"error": "invalid credentials"}), 401
    token = create_access_token(
        row["id"], row["username"], row["role"]
    )
    return jsonify({
        "id": row["id"],
        "username": row["username"],
        "access_token": token,
        "token_type": "Bearer",
    })
