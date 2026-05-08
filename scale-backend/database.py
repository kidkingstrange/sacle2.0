"""
database.py
Async MongoDB connection via Motor.
Provides a single shared client and db instance across the app.
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from config import get_settings
import logging

logger = logging.getLogger(__name__)

settings = get_settings()

# Module-level client — initialised on startup
_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def connect_db() -> None:
    """Open the MongoDB connection. Called in app startup."""
    global _client, _db
    try:
        _client = AsyncIOMotorClient(
            settings.mongodb_url,
            serverSelectionTimeoutMS=5000,
        )
        # Verify connection
        await _client.admin.command("ping")
        _db = _client[settings.mongodb_db_name]
        logger.info(f"MongoDB connected — db: '{settings.mongodb_db_name}'")

        # Ensure indexes
        await _ensure_indexes()
    except Exception as e:
        logger.error(f"MongoDB connection failed: {e}")
        raise


async def close_db() -> None:
    """Close the MongoDB connection. Called in app shutdown."""
    global _client
    if _client:
        _client.close()
        logger.info("MongoDB connection closed.")


def get_db() -> AsyncIOMotorDatabase:
    """
    Dependency injection helper.
    Usage in routers:
        db: AsyncIOMotorDatabase = Depends(get_db)
    """
    if _db is None:
        raise RuntimeError("Database not initialised. Call connect_db() first.")
    return _db


async def _ensure_indexes() -> None:
    """Create indexes on first run for query performance."""
    db = get_db()

    # Registrants collection
    await db.registrants.create_index("email")
    await db.registrants.create_index("payment_reference", unique=True, sparse=True)
    await db.registrants.create_index("payment_status")
    await db.registrants.create_index("ticket_tier")
    await db.registrants.create_index("created_at")

    logger.info("MongoDB indexes ensured.")