"""WSGI entry point for the recipes service (port 5002)."""

from recipes_service import app

if __name__ == "__main__":
    app.run(port=app.config["PORT"], debug=app.config.get("DEBUG", False))
