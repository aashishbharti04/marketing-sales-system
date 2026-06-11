"""Flask application factory.

Builds and configures the web dashboard. Security headers, session settings and
blueprints are all wired up here.
"""

from __future__ import annotations

from flask import Flask

from ..config import Config, get_config
from ..database import init_db


def create_app(config: Config | None = None) -> Flask:
    config = config or get_config()

    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.update(
        SECRET_KEY=config.secret_key,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=config.is_production,
        MAX_CONTENT_LENGTH=1 * 1024 * 1024,  # 1 MB request cap.
        JSON_SORT_KEYS=False,
    )

    init_db(config)

    from .api import api
    from .routes import pages

    app.register_blueprint(pages)
    app.register_blueprint(api, url_prefix="/api")

    @app.after_request
    def set_security_headers(response):
        # Sensible, framework-agnostic hardening headers.
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; font-src 'self'; base-uri 'self'; form-action 'self'",
        )
        return response

    return app
