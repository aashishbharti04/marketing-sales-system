"""Integration tests for the Flask web layer and JSON API."""

from __future__ import annotations

from tests.conftest import login


def test_login_page_renders(client):
    res = client.get("/login")
    assert res.status_code == 200
    assert b"Sign in" in res.data


def test_dashboard_requires_auth(client):
    res = client.get("/", follow_redirects=False)
    assert res.status_code == 302
    assert "/login" in res.headers["Location"]


def test_login_and_access_dashboard(client):
    res = login(client)
    assert res.status_code == 200
    assert b"Overview" in res.data


def test_api_requires_auth(client):
    res = client.get("/api/customers")
    assert res.status_code == 401


def test_api_create_requires_csrf(client):
    login(client)
    res = client.post("/api/customers", json={"customer_name": "X", "product_name": "Y"})
    assert res.status_code == 403  # missing CSRF token


def test_full_create_flow(client):
    login(client)
    # Fetch the dashboard to obtain a CSRF token from the session cookie.
    page = client.get("/")
    token = page.data.split(b'data-csrf="')[1].split(b'"')[0].decode()

    res = client.post(
        "/api/customers",
        json={"customer_name": "Alice", "product_name": "Laptop"},
        headers={"X-CSRF-Token": token},
    )
    assert res.status_code == 201
    assert res.get_json()["customer_name"] == "Alice"

    listing = client.get("/api/customers")
    assert listing.status_code == 200
    assert len(listing.get_json()) == 1


def test_api_validation_error(client):
    login(client)
    page = client.get("/")
    token = page.data.split(b'data-csrf="')[1].split(b'"')[0].decode()
    res = client.post(
        "/api/customers",
        json={"customer_name": "", "product_name": "Laptop"},
        headers={"X-CSRF-Token": token},
    )
    assert res.status_code == 422


def test_healthcheck(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"
