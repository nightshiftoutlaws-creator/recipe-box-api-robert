"""Recipe and Rating models (owner_id is a plain id, no users table)."""

from .extensions import db


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False)
    is_public = db.Column(db.Integer, nullable=False)
    owner_id = db.Column(db.Integer, nullable=True)
    prep_time_minutes = db.Column(db.Integer, nullable=True)


class Rating(db.Model):
    __tablename__ = "ratings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    recipe_id = db.Column(
        db.Integer, db.ForeignKey("recipes.id"), nullable=False
    )
    stars = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.String, nullable=False,
        server_default=db.func.current_timestamp(),
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id", "recipe_id", name="uq_ratings_user_recipe"
        ),
    )
