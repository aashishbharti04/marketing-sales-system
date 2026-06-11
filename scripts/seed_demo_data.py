"""Seed the database with illustrative demo data.

Run with:  python scripts/seed_demo_data.py
Safe to run multiple times; it simply adds more sample rows.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from marketing_sales_system import services  # noqa: E402
from marketing_sales_system.database import init_db  # noqa: E402


def main() -> None:
    init_db()

    customers = [
        ("Aarav Sharma", "Wireless Headphones"),
        ("Diya Patel", "Smart Watch"),
        ("Vivaan Mehta", "Bluetooth Speaker"),
        ("Anaya Iyer", "Mechanical Keyboard"),
    ]
    for name, product in customers:
        services.register_customer(name, product)

    products = [
        ("TechWorld", "Audio", "SonicPro", 1200),
        ("GadgetHub", "Wearables", "PulseFit", 850),
        ("SoundLab", "Audio", "BoomBox", 430),
        ("KeyMasters", "Accessories", "ClickMax", 2100),
    ]
    for seller, ptype, brand, stock in products:
        services.register_product(seller, ptype, brand, stock)

    orders = [
        ("Aarav Sharma", "Wireless Headphones", 2),
        ("Diya Patel", "Smart Watch", 1),
        ("Vivaan Mehta", "Bluetooth Speaker", 3),
    ]
    for name, product, qty in orders:
        services.place_order(name, product, qty)

    services.add_order_details(
        "Aarav Sharma", "+91 98765 43210", "12 MG Road, Bengaluru", "2026-07-01"
    )
    services.add_order_details(
        "Diya Patel", "+91 91234 56780", "44 Park Street, Kolkata", "2026-07-05"
    )

    services.cancel_order(
        "Vivaan Mehta", "ORD-1003", "Bluetooth Speaker", "Found a better price", True
    )

    print("Demo data seeded successfully.")


if __name__ == "__main__":
    main()
