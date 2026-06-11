"""Database engine and session management.

A single place that builds the SQLAlchemy engine from ``DATABASE_URL`` and exposes
a session factory. Supports SQLite (default, zero-config) and MySQL/MariaDB
(``mysql+pymysql://...``) without any code changes.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .config import Config, get_config
from .models import Base, User

_engine: Engine | None = None
_SessionFactory: sessionmaker | None = None


def init_engine(config: Config | None = None) -> Engine:
    """Create (once) and return the global SQLAlchemy engine."""
    global _engine, _SessionFactory
    if _engine is not None:
        return _engine

    config = config or get_config()
    connect_args = {}
    if config.database_url.startswith("sqlite"):
        # Allow usage across threads in the Flask dev server.
        connect_args = {"check_same_thread": False}

    _engine = create_engine(
        config.database_url,
        echo=False,
        future=True,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
    _SessionFactory = sessionmaker(bind=_engine, expire_on_commit=False, future=True)
    return _engine


def get_session_factory() -> sessionmaker:
    if _SessionFactory is None:
        init_engine()
    assert _SessionFactory is not None
    return _SessionFactory


@contextmanager
def session_scope() -> Iterator[Session]:
    """Provide a transactional scope around a series of operations."""
    factory = get_session_factory()
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db(config: Config | None = None) -> None:
    """Create all tables and seed the default admin account if needed."""
    config = config or get_config()
    init_engine(config)
    assert _engine is not None
    Base.metadata.create_all(_engine)

    with session_scope() as session:
        has_users = session.query(User).first() is not None
        if not has_users:
            admin = User(username=config.admin_username)
            admin.set_password(config.admin_password)
            session.add(admin)
