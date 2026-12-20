"""WSGI entry point for the gateway (port 5000)."""

from gateway_service import app

if __name__ == "__main__":
    app.run(port=app.config["PORT"], debug=app.config.get("DEBUG", False))
