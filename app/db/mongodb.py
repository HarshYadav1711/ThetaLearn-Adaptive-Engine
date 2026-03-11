"""MongoDB connection lifecycle and database access."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from pymongo import MongoClient
from pymongo.database import Database

from app.core.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_client: MongoClient | None = None


def get_db_client() -> MongoClient:
    """Return the global MongoDB client. Raises if not connected."""
    if _client is None:
        raise RuntimeError("MongoDB client not initialized; call connect_db first.")
    return _client


def get_database() -> Database:
    """Return the application database instance."""
    return get_db_client()[settings.mongodb_db_name]


def connect_db() -> None:
    """Create and store the global MongoDB client. Idempotent."""
    global _client
    if _client is not None:
        return
    _client = MongoClient(
        settings.mongodb_uri,
        serverSelectionTimeoutMS=5000,
    )
    _client.admin.command("ping")
    logger.info("mongodb_connected", db=settings.mongodb_db_name)


def close_db() -> None:
    """Close the global MongoDB client."""
    global _client
    if _client is not None:
        _client.close()
        _client = None
        logger.info("mongodb_disconnected")
