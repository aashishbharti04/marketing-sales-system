"""Pytest fixtures.

Each test runs against a fresh, isolated SQLite database so tests never touch a
developer's real data and can run in parallel CI safely.
"""

from __future__ import annotations

import importlib

import pytest


@pytest.fixture()
def app_env(tmp_path, monkeypatch):
    """Configure a throwaway database and reset module-level singletons."""
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("ADMIN_USERNAME", "admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "admin123")
    monkeypatch.setenv("APP_ENV", "development")

    # Reload modules so the new env vars and a clean engine take effect.
    from marketing_sales_system import config, database

    importlib.reload(config)
    importlib.reload(database)
    database._engine = None
    database._SessionFactory = None
    database.init_db(config.get_config())
    yield


@pytest.fixture()
def client(app_env):
    from marketing_sales_system.config import get_config
    from marketing_sales_system.web import create_app

    app = create_app(get_config())
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


def login(client):
    return client.post(
        "/login", data={"username": "admin", "password": "admin123"}, follow_redirects=True
    )
