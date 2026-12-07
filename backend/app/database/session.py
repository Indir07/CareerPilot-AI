"""SQLAlchemy engine and session factory with lazy initialization."""

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create and cache the SQLAlchemy engine using configured settings."""
    settings = get_settings()
    return create_engine(
        settings.effective_database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        connect_args={"connect_timeout": 3},
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Create and cache the SQLAlchemy session factory."""
    return sessionmaker(
        bind=get_engine(),
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


def get_db() -> Generator[Session, None, None]:
    """Yield a database session per request and ensure it closes cleanly."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def dispose_engine() -> None:
    """Dispose the cached database engine during application shutdown."""
    if get_engine.cache_info().currsize > 0:
        get_engine().dispose()
        get_engine.cache_clear()
        get_session_factory.cache_clear()
