"""Convenience launcher for the command-line interface.

Equivalent to ``python -m marketing_sales_system``. Kept at the project root so
new users have an obvious starting point, mirroring the original script.
"""

from __future__ import annotations

from marketing_sales_system.cli import run

if __name__ == "__main__":
    raise SystemExit(run())
