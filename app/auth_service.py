"""Service layer for authentication: validation, rules, and tokens.

Each function returns a dict shaped like the recipe service:
{"ok": True, ...payload..., "code": int} on success, or
{"ok": False, "error": str, "code": int} on failure. The route layer
turns that into a Flask response, so behavior stays identical.
"""

from auth_utils import create_access_token, hash_password, verify_password

from . import _DUMMY_HASH, auth_data, user_to_dict


def register_user(data):
    if not data:
        return {"ok": False, "error": "a JSON body is required", "code": 400}
    for name in ("email", "username", "password"):
        value = data.get(name)
        if not isinstance(value, str) or not value.strip():
            return {
                "ok": False,
                "error": "email, username and password are required",
                "code": 400,
            }
    email = data["email"].strip()
    username = data["username"].strip()
    password = data["password"]
    try:
        row = auth_data.create_user(email, username, hash_password(password))
    except auth_data.DuplicateUserError:
        return {
            "ok": False,
            "error": "account with those details already exists",
            "code": 409,
        }
    return {"ok": True, "user": user_to_dict(row), "code": 201}


def login_user(data):
    if not data:
        return {"ok": False, "error": "a JSON body is required", "code": 400}
    identifier = data.get("username") or data.get("email")
    password = data.get("password")
    if not isinstance(identifier, str) or not identifier.strip():
        return {"ok": False, "error": "credentials are required", "code": 400}
    if not isinstance(password, str) or not password:
        return {"ok": False, "error": "credentials are required", "code": 400}
    identifier = identifier.strip()
    row = auth_data.get_user_by_identifier(identifier)
    stored_hash = row["password_hash"] if row is not None else _DUMMY_HASH
    matched = verify_password(stored_hash, password)
    if row is None or not matched:
        return {"ok": False, "error": "invalid credentials", "code": 401}
    token = create_access_token(row["id"], row["username"], row["role"])
    return {
        "ok": True,
        "payload": {
            "id": row["id"],
            "username": row["username"],
            "access_token": token,
            "token_type": "Bearer",
        },
        "code": 200,
    }


def get_current_user(user_id):
    row = auth_data.get_user_by_id(user_id)
    if row is None:
        return {"ok": False, "error": "user not found", "code": 404}
    return {"ok": True, "user": user_to_dict(row), "code": 200}
