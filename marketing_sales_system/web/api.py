"""JSON REST API.

Every resource exposes ``GET`` (list) and ``POST`` (create) endpoints that the
front-end consumes. All create endpoints are CSRF-protected and validated by the
shared service layer.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from .. import services
from ..validation import ValidationError
from .auth import api_login_required, csrf_protect

api = Blueprint("api", __name__)


def _payload() -> dict:
    return request.get_json(silent=True) or {}


@api.errorhandler(ValidationError)
def _handle_validation_error(exc: ValidationError):
    return jsonify({"error": str(exc)}), 422


@api.get("/stats")
@api_login_required
def stats():
    return jsonify(services.get_dashboard_stats())


# --- Customers -------------------------------------------------------------


@api.get("/customers")
@api_login_required
def get_customers():
    return jsonify(services.list_customers())


@api.post("/customers")
@api_login_required
@csrf_protect
def create_customer():
    data = _payload()
    try:
        created = services.register_customer(data.get("customer_name"), data.get("product_name"))
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 422
    return jsonify(created), 201


# --- Products --------------------------------------------------------------


@api.get("/products")
@api_login_required
def get_products():
    return jsonify(services.list_products())


@api.post("/products")
@api_login_required
@csrf_protect
def create_product():
    data = _payload()
    try:
        created = services.register_product(
            data.get("seller_name"),
            data.get("product_type"),
            data.get("product_brand"),
            data.get("products_available"),
        )
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 422
    return jsonify(created), 201


# --- Orders ----------------------------------------------------------------


@api.get("/orders")
@api_login_required
def get_orders():
    return jsonify(services.list_orders())


@api.post("/orders")
@api_login_required
@csrf_protect
def create_order():
    data = _payload()
    try:
        created = services.place_order(
            data.get("customer_name"), data.get("product_name"), data.get("demanding_quantity")
        )
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 422
    return jsonify(created), 201


# --- Order details ---------------------------------------------------------


@api.get("/order-details")
@api_login_required
def get_order_details():
    return jsonify(services.list_order_details())


@api.post("/order-details")
@api_login_required
@csrf_protect
def create_order_detail():
    data = _payload()
    try:
        created = services.add_order_details(
            data.get("customer_name"),
            data.get("mobile_number"),
            data.get("address"),
            data.get("date_to_deliver"),
        )
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 422
    return jsonify(created), 201


# --- Cancellations ---------------------------------------------------------


@api.get("/cancellations")
@api_login_required
def get_cancellations():
    return jsonify(services.list_cancellations())


@api.post("/cancellations")
@api_login_required
@csrf_protect
def create_cancellation():
    data = _payload()
    try:
        created = services.cancel_order(
            data.get("customer_name"),
            data.get("order_number"),
            data.get("products_contained"),
            data.get("reason_for_cancelling"),
            data.get("confirmed"),
        )
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 422
    return jsonify(created), 201
