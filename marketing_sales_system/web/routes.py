"""HTML page routes (server-rendered shells).

These routes render the minimal HTML shells; the interactive data is loaded by
the front-end from the JSON API. This keeps the templates tiny and the behaviour
testable.
"""

from __future__ import annotations

from flask import Blueprint, redirect, render_template, request, session, url_for

from .. import services
from .auth import ensure_csrf_token, login_required

pages = Blueprint("pages", __name__)


@pages.get("/")
@login_required
def dashboard():
    return render_template("dashboard.html", csrf_token=ensure_csrf_token(), active="dashboard")


@pages.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if services.authenticate(username, password):
            session.clear()
            session["user"] = username
            ensure_csrf_token()
            next_url = request.args.get("next") or url_for("pages.dashboard")
            # Only allow local redirects.
            if not next_url.startswith("/"):
                next_url = url_for("pages.dashboard")
            return redirect(next_url)
        error = "Invalid username or password."
    return render_template("login.html", error=error)


@pages.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("pages.login"))


@pages.get("/healthz")
def healthz():
    return {"status": "ok"}
