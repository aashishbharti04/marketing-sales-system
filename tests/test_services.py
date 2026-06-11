"""Unit tests for the service / business layer."""

from __future__ import annotations

import pytest

from marketing_sales_system import services
from marketing_sales_system.validation import ValidationError


def test_authenticate_success(app_env):
    assert services.authenticate("admin", "admin123") is True


def test_authenticate_failure(app_env):
    assert services.authenticate("admin", "wrong") is False
    assert services.authenticate("", "") is False


def test_register_and_list_customer(app_env):
    services.register_customer("Alice", "Laptop")
    customers = services.list_customers()
    assert len(customers) == 1
    assert customers[0]["customer_name"] == "Alice"


def test_register_customer_requires_fields(app_env):
    with pytest.raises(ValidationError):
        services.register_customer("", "Laptop")


def test_product_stock_capped(app_env):
    with pytest.raises(ValidationError):
        services.register_product("Seller", "Type", "Brand", 999999)


def test_order_quantity_must_be_positive(app_env):
    with pytest.raises(ValidationError):
        services.place_order("Bob", "Mouse", 0)


def test_phone_validation(app_env):
    with pytest.raises(ValidationError):
        services.add_order_details("Bob", "abc", "Some address", "2026-07-01")


def test_invalid_date_rejected(app_env):
    with pytest.raises(ValidationError):
        services.add_order_details("Bob", "+91 9876543210", "Addr", "not-a-date")


def test_dashboard_stats(app_env):
    services.register_customer("Alice", "Laptop")
    services.register_product("Seller", "Type", "Brand", 100)
    stats = services.get_dashboard_stats()
    assert stats["customers"] == 1
    assert stats["products"] == 1
    assert stats["total_stock"] == 100


def test_listing_returns_all_rows(app_env):
    """Regression test for the original bug where only the first row showed."""
    for i in range(5):
        services.register_customer(f"Customer {i}", "Product")
    assert len(services.list_customers()) == 5
