"""Analytical and Operational Query Functions for PostgreSQL Serving Layer."""

from typing import Any, Dict, List, Optional
from src.database.connection import DatabaseConnectionManager


class DatabaseQueryService:
    """Provides high-performance analytical queries against PostgreSQL serving tables."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    async def get_latest_station_metrics(self, station_id: str) -> Optional[Dict[str, Any]]:
        """Fetch the latest hourly summary record for a specific station."""
        sql = """
        SELECT *
        FROM gold_station_hourly_mart
        WHERE station_id = $1
        ORDER BY observation_hour_utc DESC
        LIMIT 1;
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(sql, station_id)
            return dict(row) if row else None

    async def get_top_worst_aqi_stations(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch stations with the highest (worst) AQI readings across their latest records."""
        sql = """
        WITH latest_ranks AS (
            SELECT *,
                   ROW_NUMBER() OVER(PARTITION BY station_id ORDER BY observation_hour_utc DESC) as rn
            FROM gold_station_hourly_mart
        )
        SELECT station_id, observation_hour_utc, avg_pm25, avg_pm10, avg_wind_speed_mps, aqi_value, aqi_category, dominant_pollutant
        FROM latest_ranks
        WHERE rn = 1 AND aqi_value IS NOT NULL
        ORDER BY aqi_value DESC
        LIMIT $1;
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(sql, limit)
            return [dict(r) for r in rows]

    async def get_wind_particulate_correlation_data(self, station_id: str, limit_hours: int = 24) -> List[Dict[str, Any]]:
        """Fetch wind speed and PM2.5 time-series to analyze pollutant dispersion."""
        sql = """
        SELECT observation_hour_utc, avg_wind_speed_mps, avg_pm25, avg_pm10, aqi_value
        FROM gold_station_hourly_mart
        WHERE station_id = $1 AND avg_wind_speed_mps IS NOT NULL AND avg_pm25 IS NOT NULL
        ORDER BY observation_hour_utc DESC
        LIMIT $2;
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(sql, station_id, limit_hours)
            return [dict(r) for r in rows]
