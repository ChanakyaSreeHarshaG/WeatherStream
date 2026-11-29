"""Database Migration Runner."""

import logging
from pathlib import Path
from src.database.connection import DatabaseConnectionManager

logger = logging.getLogger("weatherstream.database.migrations")


async def apply_migrations(db_manager: DatabaseConnectionManager) -> None:
    """Execute schema.sql against PostgreSQL database."""
    schema_path = Path(__file__).parent / "schema.sql"
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    pool = await db_manager.get_pool()
    async with pool.acquire() as conn:
        logger.info("Applying database migrations from schema.sql...")
        await conn.execute(schema_sql)
        logger.info("Database migrations applied successfully.")
