"""WSGI entry point. The app lives in the app/ package."""

from app import app

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False))
