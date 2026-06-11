"""Authentication helpers for the web layer.

Session-based auth with a CSRF token issued per session. The token is required
on every state-changing API request, mitigating cross-site request forgery.
"""

from __future__ import annotations

import secrets
from functools import wraps

from flask import jsonify, redirect, request, session, url_for


def is_logged_in() -> bool:
    return bool(session.get("user"))


def ensure_csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def login_required(view):
    """Protect HTML page routes; redirect anonymous users to the login page."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for("pages.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def api_login_required(view):
    """Protect JSON API routes; return 401 instead of redirecting."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            return jsonify({"error": "Authentication required."}), 401
        return view(*args, **kwargs)

    return wrapped


def csrf_protect(view):
    """Reject state-changing requests without a valid CSRF token."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        sent = request.headers.get("X-CSRF-Token") or (request.json or {}).get("csrf_token")
        if not sent or sent != session.get("csrf_token"):
            return jsonify({"error": "Invalid or missing CSRF token."}), 403
        return view(*args, **kwargs)

    return wrapped
