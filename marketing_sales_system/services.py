"""Business/service layer.

All create/read operations live here so that both the CLI and the web dashboard
share a single, well-tested implementation. This removes the heavy duplication
of the original code, where each of the ten menu branches re-implemented its own
connect/insert/commit logic.
"""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import func, select

from .config import get_config
from .database import session_scope
from .models import Cancellation, Customer, Order, OrderDetail, Product, User
from .validation import (
    ValidationError,
    parse_bool,
    parse_date,
    phone_number,
    positive_int,
    required_text,
)

# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------


def authenticate(username: str, password: str) -> bool:
    """Return True when the credentials match a stored user."""
    username = (username or "").strip()
    if not username or not password:
        return False
    with session_scope() as session:
        user = session.scalar(select(User).where(User.username == username))
        return bool(user and user.check_password(password))


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------


def register_customer(customer_name: str, product_name: str) -> dict:
    customer = Customer(
        customer_name=required_text(customer_name, "Customer name", max_length=80),
        product_name=required_text(product_name, "Product name", max_length=80),
    )
    with session_scope() as session:
        session.add(customer)
        session.flush()
        return customer.to_dict()


def list_customers() -> list[dict]:
    with session_scope() as session:
        rows: Sequence[Customer] = session.scalars(select(Customer).order_by(Customer.id)).all()
        return [row.to_dict() for row in rows]


# ---------------------------------------------------------------------------
# Products / inventory
# ---------------------------------------------------------------------------


def register_product(
    seller_name: str, product_type: str, product_brand: str, products_available
) -> dict:
    max_stock = get_config().max_stock_per_product
    product = Product(
        seller_name=required_text(seller_name, "Seller name", max_length=80),
        product_type=required_text(product_type, "Product type", max_length=60),
        product_brand=required_text(product_brand, "Product brand", max_length=80),
        products_available=positive_int(
            products_available, "Products available", minimum=0, maximum=max_stock
        ),
    )
    with session_scope() as session:
        session.add(product)
        session.flush()
        return product.to_dict()


def list_products() -> list[dict]:
    with session_scope() as session:
        rows = session.scalars(select(Product).order_by(Product.id)).all()
        return [row.to_dict() for row in rows]


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------


def place_order(customer_name: str, product_name: str, demanding_quantity) -> dict:
    order = Order(
        customer_name=required_text(customer_name, "Customer name", max_length=80),
        product_name=required_text(product_name, "Product name", max_length=80),
        demanding_quantity=positive_int(demanding_quantity, "Quantity", minimum=1),
    )
    with session_scope() as session:
        session.add(order)
        session.flush()
        return order.to_dict()


def list_orders() -> list[dict]:
    with session_scope() as session:
        rows = session.scalars(select(Order).order_by(Order.id)).all()
        return [row.to_dict() for row in rows]


# ---------------------------------------------------------------------------
# Order / delivery details
# ---------------------------------------------------------------------------


def add_order_details(
    customer_name: str, mobile_number: str, address: str, date_to_deliver
) -> dict:
    detail = OrderDetail(
        customer_name=required_text(customer_name, "Customer name", max_length=80),
        mobile_number=phone_number(mobile_number),
        address=required_text(address, "Address", max_length=999),
        date_to_deliver=parse_date(date_to_deliver, "Delivery date"),
    )
    with session_scope() as session:
        session.add(detail)
        session.flush()
        return detail.to_dict()


def list_order_details() -> list[dict]:
    with session_scope() as session:
        rows = session.scalars(select(OrderDetail).order_by(OrderDetail.id)).all()
        return [row.to_dict() for row in rows]


# ---------------------------------------------------------------------------
# Cancellations
# ---------------------------------------------------------------------------


def cancel_order(
    customer_name: str,
    order_number: str,
    products_contained: str,
    reason_for_cancelling: str,
    confirmed,
) -> dict:
    cancellation = Cancellation(
        customer_name=required_text(customer_name, "Customer name", max_length=80),
        order_number=required_text(order_number, "Order number", max_length=40),
        products_contained=required_text(products_contained, "Products contained", max_length=120),
        reason_for_cancelling=required_text(reason_for_cancelling, "Reason", max_length=999),
        confirmed=parse_bool(confirmed),
    )
    with session_scope() as session:
        session.add(cancellation)
        session.flush()
        return cancellation.to_dict()


def list_cancellations() -> list[dict]:
    with session_scope() as session:
        rows = session.scalars(select(Cancellation).order_by(Cancellation.id)).all()
        return [row.to_dict() for row in rows]


# ---------------------------------------------------------------------------
# Dashboard aggregates
# ---------------------------------------------------------------------------


def get_dashboard_stats() -> dict:
    """Return high-level counts used by the dashboard summary cards."""
    with session_scope() as session:
        total_stock = session.scalar(select(func.coalesce(func.sum(Product.products_available), 0)))
        return {
            "customers": session.scalar(select(func.count()).select_from(Customer)),
            "products": session.scalar(select(func.count()).select_from(Product)),
            "orders": session.scalar(select(func.count()).select_from(Order)),
            "order_details": session.scalar(select(func.count()).select_from(OrderDetail)),
            "cancellations": session.scalar(select(func.count()).select_from(Cancellation)),
            "total_stock": int(total_stock or 0),
        }


__all__ = [
    "ValidationError",
    "authenticate",
    "register_customer",
    "list_customers",
    "register_product",
    "list_products",
    "place_order",
    "list_orders",
    "add_order_details",
    "list_order_details",
    "cancel_order",
    "list_cancellations",
    "get_dashboard_stats",
]
