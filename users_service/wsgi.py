"""WSGI entry point for the users service (run on port 5001)."""

from users_service import app

if __name__ == "__main__":
    app.run(port=app.config["PORT"], debug=app.config.get("DEBUG", False))
