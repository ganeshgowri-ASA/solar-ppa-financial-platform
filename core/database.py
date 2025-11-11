"""
Database connection and session management module.

This module provides:
- Database engine creation with connection pooling
- Session management with context managers
- Support for both SQLite and PostgreSQL
- Thread-safe session handling
- Connection pooling for production use
"""

import os
from contextlib import contextmanager
from typing import Generator, Optional

from sqlalchemy import create_engine, event, pool
from sqlalchemy.engine import Engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, scoped_session, sessionmaker

# Base class for all models
Base = declarative_base()

# Global variables for engine and session factory
_engine: Optional[Engine] = None
_SessionLocal: Optional[sessionmaker] = None


def get_database_url() -> str:
    """
    Get database URL from environment variables or use default SQLite.

    Environment variables:
    - DATABASE_URL: Full database URL
    - DB_TYPE: 'sqlite' or 'postgresql'
    - DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD: For PostgreSQL

    Returns:
        str: Database connection URL
    """
    # Check for direct DATABASE_URL first
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    # Build URL based on DB_TYPE
    db_type = os.getenv("DB_TYPE", "sqlite").lower()

    if db_type == "sqlite":
        db_path = os.getenv("SQLITE_DB_PATH", "solar_ppa.db")
        return f"sqlite:///{db_path}"

    elif db_type == "postgresql":
        db_host = os.getenv("DB_HOST", "localhost")
        db_port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME", "solar_ppa")
        db_user = os.getenv("DB_USER", "postgres")
        db_password = os.getenv("DB_PASSWORD", "")

        return f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    else:
        raise ValueError(f"Unsupported database type: {db_type}")


def _configure_sqlite(engine: Engine) -> None:
    """
    Configure SQLite-specific settings.

    Args:
        engine: SQLAlchemy engine
    """
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        """Enable foreign keys and optimize SQLite settings."""
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA temp_store=MEMORY")
        cursor.execute("PRAGMA cache_size=-64000")  # 64MB cache
        cursor.close()


def create_database_engine(
    database_url: Optional[str] = None,
    echo: bool = False,
    pool_size: int = 5,
    max_overflow: int = 10,
    pool_pre_ping: bool = True,
) -> Engine:
    """
    Create and configure database engine with connection pooling.

    Args:
        database_url: Database connection URL (if None, uses get_database_url())
        echo: Whether to log SQL statements
        pool_size: Number of connections to maintain
        max_overflow: Maximum overflow connections
        pool_pre_ping: Test connections before using

    Returns:
        Engine: Configured SQLAlchemy engine
    """
    if database_url is None:
        database_url = get_database_url()

    # SQLite-specific configuration
    if database_url.startswith("sqlite"):
        engine = create_engine(
            database_url,
            echo=echo,
            connect_args={"check_same_thread": False},
            poolclass=pool.StaticPool,  # Single connection pool for SQLite
        )
        _configure_sqlite(engine)

    # PostgreSQL configuration
    else:
        engine = create_engine(
            database_url,
            echo=echo,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_pre_ping=pool_pre_ping,
            pool_recycle=3600,  # Recycle connections after 1 hour
        )

    return engine


def init_db(
    database_url: Optional[str] = None,
    echo: bool = False,
    create_tables: bool = True,
) -> None:
    """
    Initialize database engine and session factory.

    Args:
        database_url: Database connection URL
        echo: Whether to log SQL statements
        create_tables: Whether to create tables if they don't exist
    """
    global _engine, _SessionLocal

    _engine = create_database_engine(database_url, echo=echo)

    _SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=_engine,
    )

    if create_tables:
        # Import models to ensure they're registered
        from core import models  # noqa: F401
        Base.metadata.create_all(bind=_engine)


def get_engine() -> Engine:
    """
    Get the global database engine.

    Returns:
        Engine: SQLAlchemy engine

    Raises:
        RuntimeError: If database not initialized
    """
    if _engine is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _engine


def get_session_factory() -> sessionmaker:
    """
    Get the global session factory.

    Returns:
        sessionmaker: SQLAlchemy session factory

    Raises:
        RuntimeError: If database not initialized
    """
    if _SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _SessionLocal


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.

    Automatically commits on success and rolls back on exceptions.
    Ensures session is always closed.

    Yields:
        Session: SQLAlchemy session

    Example:
        with get_db_session() as session:
            project = session.query(Project).first()
    """
    session_factory = get_session_factory()
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function for FastAPI to inject database sessions.

    Yields:
        Session: SQLAlchemy session

    Example:
        @app.get("/projects")
        def get_projects(db: Session = Depends(get_db)):
            return db.query(Project).all()
    """
    session_factory = get_session_factory()
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def create_scoped_session() -> scoped_session:
    """
    Create a thread-local scoped session.

    Useful for multi-threaded applications where each thread
    needs its own session.

    Returns:
        scoped_session: Thread-local session
    """
    session_factory = get_session_factory()
    return scoped_session(session_factory)


def dispose_engine() -> None:
    """
    Dispose of the database engine and close all connections.

    Should be called when shutting down the application.
    """
    global _engine
    if _engine:
        _engine.dispose()
        _engine = None


# Utility functions for testing

def reset_database() -> None:
    """
    Drop all tables and recreate them.

    WARNING: This will delete all data!
    Only use in development/testing.
    """
    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def get_db_info() -> dict:
    """
    Get database connection information.

    Returns:
        dict: Database information (without credentials)
    """
    engine = get_engine()
    return {
        "dialect": engine.dialect.name,
        "driver": engine.driver,
        "pool_size": engine.pool.size() if hasattr(engine.pool, "size") else None,
        "echo": engine.echo,
    }
