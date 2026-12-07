"""SQLAlchemy models mirroring the existing SQLite schema.

These map onto tables that db.py already creates via sqlite3. They are
for ORM reads and writes and are not used to create or migrate the
tables, so defaults and collation stay defined at the table level.
"""

from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, nullable=False, unique=True)
    username = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    created_at = db.Column(
        db.String, nullable=False,
        server_default=db.func.current_timestamp(),
    )
    role = db.Column(db.String, nullable=False, server_default="user")

    recipes = db.relationship("Recipe", back_populates="owner")
    ratings = db.relationship("Rating", back_populates="user")


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False)
    is_public = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    prep_time_minutes = db.Column(db.Integer, nullable=True)

    owner = db.relationship("User", back_populates="recipes")
    ratings = db.relationship("Rating", back_populates="recipe")


class Rating(db.Model):
    __tablename__ = "ratings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    recipe_id = db.Column(
        db.Integer, db.ForeignKey("recipes.id"), nullable=False
    )
    stars = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.String, nullable=False,
        server_default=db.func.current_timestamp(),
    )

    user = db.relationship("User", back_populates="ratings")
    recipe = db.relationship("Recipe", back_populates="ratings")

    __table_args__ = (
        db.UniqueConstraint(
            "user_id", "recipe_id", name="uq_ratings_user_recipe"
        ),
    )
