"""PostgreSQL Database Connection Manager using asyncpg."""

import os
from typing import Optional
import asyncpg
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnectionManager:
    """Manages asynchronous connection pool for PostgreSQL serving layer."""

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        min_size: int = 2,
        max_size: int = 10,
    ):
        self.host = host or os.getenv("POSTGRES_HOST", "localhost")
        self.port = int(port or os.getenv("POSTGRES_PORT", 5432))
        self.database = database or os.getenv("POSTGRES_DB", "weatherstream")
        self.user = user or os.getenv("POSTGRES_USER", "weatherstream_user")
        self.password = password or os.getenv("POSTGRES_PASSWORD", "weatherstream_password")
        self.min_size = min_size
        self.max_size = max_size
        self._pool: Optional[asyncpg.Pool] = None

    async def get_pool(self) -> asyncpg.Pool:
        """Lazily initialize connection pool."""
        if self._pool is None or self._pool._loop.is_closed():
            self._pool = await asyncpg.create_pool(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                min_size=self.min_size,
                max_size=self.max_size,
                timeout=2.0,
            )
        return self._pool

    async def close(self) -> None:
        """Close all connections in the pool."""
        if self._pool:
            await self._pool.close()
            self._pool = None

    async def __aenter__(self):
        await self.get_pool()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
