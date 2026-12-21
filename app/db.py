"""
db.py — Database connection and configuration.

Sets up the asynchronous SQLAlchemy 2.0 engine, the session factory, the
declarative Base class (which all models inherit from) and a FastAPI
dependency (`get_session`) that hands a database session to each request.

We use the ASYNC engine (asyncpg driver) so every database call can use
async / await instead of blocking the server.
"""

import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

# Load environment variables from the .env file (keeps secrets out of the code).
load_dotenv()


def _build_async_url() -> str:
    """
    Read the connection string from .env and turn it into an async URL.

    Our Neon database URL is a standard libpq URL that starts with
    `postgresql://` and carries query params like `?sslmode=require`.
    The async driver (asyncpg) needs the `postgresql+asyncpg://` prefix and
    does NOT understand those libpq query params, so we strip them and pass
    SSL separately via `connect_args` in `create_async_engine`.
    """
    raw_url = os.getenv("db_conn_str")
    if not raw_url:
        raise RuntimeError("db_conn_str is not set in the .env file")

    # Swap the driver prefix for the async driver.
    async_url = raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    # Drop the libpq-only query string (e.g. ?sslmode=require&channel_binding=require).
    async_url = async_url.split("?", 1)[0]
    return async_url


# The async engine manages the pool of database connections.
# `connect_args={"ssl": True}` enables the SSL that Neon (our Postgres host) requires.
engine = create_async_engine(
    _build_async_url(),
    echo=False,          # set True to see the SQL being run (useful when debugging)
    connect_args={"ssl": True},
)

# A factory that produces new AsyncSession objects bound to our engine.
# `expire_on_commit=False` lets us keep using objects after a commit.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models (SQLAlchemy 2.0 style)."""
    pass


async def get_session() -> AsyncSession:
    """
    FastAPI dependency that yields a database session and always closes it.

    Using `async with` guarantees the session is cleaned up even if the
    request raises an error.
    """
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    """
    Create all database tables that don't exist yet.

    Called once on application startup (see the lifespan handler in main.py).
    """
    # Importing the models module here ensures the tables are registered on
    # Base.metadata before we create them.
    from app.models import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
