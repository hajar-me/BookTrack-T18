"""BookTrack Flask REST API (no server-side HTML rendering)."""
from flask import Flask
from flask_cors import CORS
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from repository import check_tables
from werkzeug.exceptions import HTTPException
from config import Config
from db import close_db, configure
from utils.responses import ApiError, error, success
from utils.security import jwt
from routes.auth import auth_bp
from routes.books import books_bp
from routes.clubs import clubs_bp
from routes.reading import reading_bp
from routes.admin import admin_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config is not None:
        app.config.update(test_config)

    key = app.config["JWT_SECRET_KEY"]
    if not key or key == "REPLACE_WITH_RANDOM_SECRET" or len(key) < 32:
        raise RuntimeError("Run python setup_local.py and configure a secure JWT secret in .env.")

    CORS(app, resources={r"/api/.*": {"origins": app.config["FRONTEND_ORIGINS"]}})
    configure(app)
    jwt.init_app(app)
    app.extensions["booktrack_blocklist"] = {}
    app.teardown_appcontext(close_db)

    for blueprint in (auth_bp, books_bp, clubs_bp, reading_bp, admin_bp):
        app.register_blueprint(blueprint)

    @app.get("/")
    @app.get("/api/health")
    def health():
        return success(message="BookTrack backend is running!")

    @app.get("/api/health/db")
    def database_health():
        # Check that all five expected tables exist, not just the MySQL server.
        check_tables()
        return success(message="Database connection and expected tables are available.")

    @app.errorhandler(ApiError)
    def handle_api_error(exc):
        return error(exc.message, exc.status)

    @app.errorhandler(IntegrityError)
    def handle_conflict(exc):
        app.logger.warning("Database integrity constraint failed (code %s)", type(exc.orig).__name__ if hasattr(exc, "orig") else type(exc).__name__)
        return error("This operation conflicts with an existing record or database constraint.", 409)

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(exc):
        app.logger.error("Database operation failed (code %s)", type(exc.orig).__name__ if hasattr(exc, "orig") else type(exc).__name__)
        return error("Database operation failed. Check database setup or server availability.", 500)

    @app.errorhandler(HTTPException)
    def handle_http_error(exc):
        return error(exc.description, exc.code)

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc):
        app.logger.exception("Unexpected server error")
        return error("An unexpected server error occurred.", 500)

    return app


if __name__ == "__main__":
    # Local demo only. Never expose the development server to the Internet.
    create_app().run(host="127.0.0.1", port=5000, debug=False)
