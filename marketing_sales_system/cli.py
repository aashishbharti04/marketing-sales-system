"""Command-line interface.

A faithful, secured rewrite of the original menu-driven program. It exposes the
same ten operations behind the same login gate, but with parameterised queries,
input validation, error handling and a clean, table-formatted display (the
original printed only the first row of every listing because of a stray
``break`` in each loop).
"""

from __future__ import annotations

import getpass
from collections.abc import Callable

from . import services
from .config import get_config
from .database import init_db
from .validation import ValidationError

MENU = """
============================================
   MARKETING SYSTEM AND SALES SYSTEM
============================================
  1.  Register a customer
  2.  Register a product / seller
  3.  Place an order
  4.  Add order (delivery) details
  5.  Cancel an order
  6.  Display customers
  7.  Display product availability
  8.  Display order placements
  9.  Display order details
 10.  Display cancellations
  0.  Logout & exit
--------------------------------------------"""


def _prompt(label: str) -> str:
    return input(f"  {label}: ").strip()


def _print_table(rows: list[dict], title: str) -> None:
    print(f"\n  {title} ({len(rows)} record(s))")
    print("  " + "-" * 44)
    if not rows:
        print("  No records found yet.")
        return
    for row in rows:
        rendered = ", ".join(f"{key}={value}" for key, value in row.items())
        print(f"  - {rendered}")


def _login() -> bool:
    print("\n  Please log in to continue.")
    username = _prompt("Username")
    password = getpass.getpass("  Password: ")
    if services.authenticate(username, password):
        print("\n  Welcome! Login successful.\n")
        return True
    print("\n  Invalid credentials.\n")
    return False


# Each menu action is a small function; this dict replaces the original
# 100-line if/elif chain and makes the menu trivially extensible.
def _build_actions() -> dict[int, Callable[[], None]]:
    def register_customer() -> None:
        result = services.register_customer(_prompt("Customer name"), _prompt("Product name"))
        print(f"  Registered customer #{result['id']}.")

    def register_product() -> None:
        max_stock = get_config().max_stock_per_product
        result = services.register_product(
            _prompt("Seller name"),
            _prompt("Product type"),
            _prompt("Product brand"),
            _prompt(f"Products available (max {max_stock})"),
        )
        print(f"  Registered product #{result['id']}.")

    def place_order() -> None:
        result = services.place_order(
            _prompt("Customer name"), _prompt("Product name"), _prompt("Quantity")
        )
        print(f"  Placed order #{result['id']}.")

    def add_details() -> None:
        result = services.add_order_details(
            _prompt("Customer name"),
            _prompt("Mobile number"),
            _prompt("Address"),
            _prompt("Delivery date (YYYY-MM-DD)"),
        )
        print(f"  Saved order details #{result['id']}.")

    def cancel_order() -> None:
        result = services.cancel_order(
            _prompt("Customer name"),
            _prompt("Order number"),
            _prompt("Products contained"),
            _prompt("Reason for cancelling"),
            _prompt("Confirm cancellation? (yes/no)"),
        )
        print(f"  Recorded cancellation #{result['id']}.")

    return {
        1: register_customer,
        2: register_product,
        3: place_order,
        4: add_details,
        5: cancel_order,
        6: lambda: _print_table(services.list_customers(), "Customers"),
        7: lambda: _print_table(services.list_products(), "Products"),
        8: lambda: _print_table(services.list_orders(), "Order placements"),
        9: lambda: _print_table(services.list_order_details(), "Order details"),
        10: lambda: _print_table(services.list_cancellations(), "Cancellations"),
    }


def run() -> int:
    """Entry point for the CLI. Returns a process exit code."""
    init_db()
    print("  Database connected successfully.")

    if not _login():
        return 1

    actions = _build_actions()
    while True:
        print(MENU)
        raw = input("  Enter your choice: ").strip()
        try:
            choice = int(raw)
        except ValueError:
            print("  Please enter a number.")
            continue

        if choice == 0:
            print("\n  Goodbye!")
            return 0

        action = actions.get(choice)
        if action is None:
            print("  Unknown option. Try again.")
            continue

        try:
            action()
        except ValidationError as exc:
            print(f"  Input error: {exc}")
        except Exception as exc:  # pragma: no cover - defensive catch-all.
            print(f"  Something went wrong: {exc}")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(run())
