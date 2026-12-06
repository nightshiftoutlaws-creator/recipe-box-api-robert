"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

from functools import wraps

import jwt
from dotenv import load_dotenv
from flask import Flask, g, jsonify, request

load_dotenv()

from auth_utils import (create_access_token, decode_access_token,  # noqa: E402
                        hash_password, verify_password)
from config import DevelopmentConfig, ProductionConfig, TestingConfig  # noqa: E402
from .db import get_db, init_db  # noqa: E402,F401
from .extensions import cache, db, limiter, migrate  # noqa: E402


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def create_app(config_name: str = "development"):
    """Build and return a Flask app configured for the given environment."""
    app = Flask(__name__)
    app.config.from_object(CONFIG_MAP.get(config_name, ProductionConfig))

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    from .auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix="")
    from .recipe_routes import recipes_bp
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    return app


def require_auth(view):
    """Reject the request unless it carries a valid Bearer token."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify(
                {"error": "missing or invalid Authorization header"}
            ), 401
        token = header[len("Bearer "):].strip()
        if not token:
            return jsonify(
                {"error": "missing or invalid Authorization header"}
            ), 401
        try:
            claims = decode_access_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify(
                {"error": "token expired", "code": "token_expired"}
            ), 401
        except jwt.PyJWTError:
            return jsonify(
                {"error": "invalid token", "code": "token_invalid"}
            ), 401
        g.current_user_id = int(claims["sub"])
        g.current_username = claims.get("username")
        g.current_role = claims.get("role", "user")
        return view(*args, **kwargs)
    return wrapper


def optional_auth(view):
    """Populate identity when a token is present. Absent is fine."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.current_user_id = None
        g.current_username = None
        g.current_role = None
        header = request.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            token = header[len("Bearer "):].strip()
            if not token:
                return jsonify(
                    {"error": "missing or invalid Authorization header"}
                ), 401
            try:
                claims = decode_access_token(token)
            except jwt.ExpiredSignatureError:
                return jsonify(
                    {"error": "token expired", "code": "token_expired"}
                ), 401
            except jwt.PyJWTError:
                return jsonify(
                    {"error": "invalid token", "code": "token_invalid"}
                ), 401
            g.current_user_id = int(claims["sub"])
            g.current_username = claims.get("username")
            g.current_role = claims.get("role", "user")
        return view(*args, **kwargs)
    return wrapper


def recipe_to_dict(row):
    if hasattr(row, "id"):
        id_ = row.id
        title = row.title
        ingredients = row.ingredients
        instructions = row.instructions
        is_public = row.is_public
        user_id = row.user_id
    else:
        id_ = row["id"]
        title = row["title"]
        ingredients = row["ingredients"]
        instructions = row["instructions"]
        is_public = row["is_public"]
        user_id = row["user_id"]
    return {
        "id": id_,
        "title": title,
        "ingredients": ingredients,
        "instructions": instructions,
        "is_public": bool(is_public),
        "user_id": user_id,
    }


def require_recipe_access(view):
    """Load the recipe and refuse callers who may not modify it.

    Must be applied inside require_auth: it relies on g.current_user_id
    and g.current_role, which require_auth populates from the token.
    """
    @wraps(view)
    def wrapper(recipe_id, *args, **kwargs):
        from .recipe_data import get_recipe_by_id
        recipe = get_recipe_by_id(recipe_id)
        if recipe is None:
            return jsonify({"error": "recipe not found"}), 404
        if g.current_role != "admin":
            owner = recipe.owner
            if owner is None or owner.id != g.current_user_id:
                return jsonify({"error": "you do not own this recipe"}), 403
        g.recipe = recipe
        return view(recipe_id, *args, **kwargs)
    return wrapper


def user_to_dict(row):
    """Serialize a user row or model. Never includes password_hash."""
    if hasattr(row, "id"):
        id_ = row.id
        email = row.email
        username = row.username
        created_at = row.created_at
    else:
        id_ = row["id"]
        email = row["email"]
        username = row["username"]
        created_at = row["created_at"]
    return {
        "id": id_,
        "email": email,
        "username": username,
        "created_at": created_at,
    }


# Burned through whenever no user matches, so that a missing account and
# a wrong password cost the same wall-clock time. Without this, the fast
# path leaks which usernames exist even though the response is identical.
_DUMMY_HASH = hash_password("timing-parity-placeholder")


app = create_app("development")
