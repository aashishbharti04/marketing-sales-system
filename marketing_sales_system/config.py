"""Application configuration.

All configuration is sourced from environment variables (optionally loaded from a
local ``.env`` file) so that no secrets are ever committed to source control.
This replaces the original hard-coded database password and login credentials.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:  # python-dotenv is optional at runtime but recommended for local dev.
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv simply not installed.
    pass


# Project root (two levels up from this file: package/ -> project/).
BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"


def _default_database_url() -> str:
    """Return a zero-config SQLite URL by default.

    Set ``DATABASE_URL`` to a MySQL DSN (e.g.
    ``mysql+pymysql://root:password@localhost/marketing_system``) to use MySQL
    instead, preserving the original project's database backend.
    """
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    sqlite_path = INSTANCE_DIR / "marketing_sales.db"
    return f"sqlite:///{sqlite_path}"


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Config:
    """Immutable, validated application configuration."""

    # Core
    database_url: str = field(
        default_factory=lambda: os.getenv("DATABASE_URL") or _default_database_url()
    )
    secret_key: str = field(
        default_factory=lambda: os.getenv("SECRET_KEY", "dev-only-insecure-change-me")
    )
    environment: str = field(default_factory=lambda: os.getenv("APP_ENV", "development"))

    # Default seeded admin account (used only when the users table is empty).
    admin_username: str = field(default_factory=lambda: os.getenv("ADMIN_USERNAME", "admin"))
    admin_password: str = field(default_factory=lambda: os.getenv("ADMIN_PASSWORD", "admin123"))

    # Web server
    host: str = field(default_factory=lambda: os.getenv("HOST", "127.0.0.1"))
    port: int = field(default_factory=lambda: int(os.getenv("PORT", "5000")))

    # Inventory rule preserved from the original system (max stock per product).
    max_stock_per_product: int = field(
        default_factory=lambda: int(os.getenv("MAX_STOCK_PER_PRODUCT", "3000"))
    )

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod"}

    @property
    def debug(self) -> bool:
        return _as_bool(os.getenv("DEBUG"), default=not self.is_production)

    def validate(self) -> None:
        """Fail fast on insecure production configuration."""
        if self.is_production:
            if self.secret_key == "dev-only-insecure-change-me":
                raise RuntimeError("SECRET_KEY must be set to a strong value in production.")
            if self.admin_password == "admin123":
                raise RuntimeError("ADMIN_PASSWORD must be changed from the default in production.")


def get_config() -> Config:
    """Build (and lightly validate) the active configuration."""
    config = Config()
    config.validate()
    return config
