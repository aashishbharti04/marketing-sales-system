"""SQLAlchemy ORM models.

These models faithfully preserve the five entities from the original system
(customers, product brands/inventory, order placements, order/delivery details
and order cancellations) while fixing the schema bugs from the original script:

* ``mobile_number`` is stored as text (the original ``int(10)`` truncated
  leading zeros and overflowed),
* ``date_to_deliver`` is a real date instead of ``int(3)``,
* a ``varachar`` typo is corrected,
* every table gets a surrogate primary key plus ``created_at`` audit column.

Using the ORM also means every query is parameterised, which removes the SQL
injection vulnerability present throughout the original code.
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash


class Base(DeclarativeBase):
    """Declarative base for all models."""


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class User(Base, TimestampMixin):
    """Authenticated dashboard/CLI user with a securely hashed password."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)


class Customer(Base, TimestampMixin):
    """A registered customer and the product they are associated with."""

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    product_name: Mapped[str] = mapped_column(String(80), nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "product_name": self.product_name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Product(Base, TimestampMixin):
    """A product/brand record with available inventory."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    seller_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    product_type: Mapped[str] = mapped_column(String(60), nullable=False)
    product_brand: Mapped[str] = mapped_column(String(80), nullable=False)
    products_available: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "seller_name": self.seller_name,
            "product_type": self.product_type,
            "product_brand": self.product_brand,
            "products_available": self.products_available,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Order(Base, TimestampMixin):
    """An order placement: a customer demanding a quantity of a product."""

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    product_name: Mapped[str] = mapped_column(String(80), nullable=False)
    demanding_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    details: Mapped[list[OrderDetail]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "product_name": self.product_name,
            "demanding_quantity": self.demanding_quantity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class OrderDetail(Base, TimestampMixin):
    """Delivery details attached to an order."""

    __tablename__ = "order_details"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int | None] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=True
    )
    customer_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    mobile_number: Mapped[str] = mapped_column(String(20), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    date_to_deliver: Mapped[date] = mapped_column(Date, nullable=False)

    order: Mapped[Order | None] = relationship(back_populates="details")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_id": self.order_id,
            "customer_name": self.customer_name,
            "mobile_number": self.mobile_number,
            "address": self.address,
            "date_to_deliver": self.date_to_deliver.isoformat() if self.date_to_deliver else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Cancellation(Base, TimestampMixin):
    """A cancellation request for an existing order."""

    __tablename__ = "cancellations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    order_number: Mapped[str] = mapped_column(String(40), nullable=False)
    products_contained: Mapped[str] = mapped_column(String(120), nullable=False)
    reason_for_cancelling: Mapped[str] = mapped_column(Text, nullable=False)
    confirmed: Mapped[bool] = mapped_column(default=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "order_number": self.order_number,
            "products_contained": self.products_contained,
            "reason_for_cancelling": self.reason_for_cancelling,
            "confirmed": self.confirmed,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
