"""Database Synchronization Service for PostgreSQL Serving Layer."""

from datetime import datetime, timezone
import json
import logging
from typing import Any, Dict, List, Optional
from src.database.connection import DatabaseConnectionManager

logger = logging.getLogger("weatherstream.database.sync")


class DatabaseSyncService:
    """Synchronizes metadata, state watermarks, and Gold analytical marts into PostgreSQL."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    async def upsert_station(
        self,
        station_id: str,
        network_name: str,
        latitude: float,
        longitude: float,
        station_name: Optional[str] = None,
        country_code: Optional[str] = None,
        is_active: bool = True,
    ) -> None:
        """Register or update station in monitoring_stations."""
        sql = """
        INSERT INTO monitoring_stations (
            station_id, network_name, station_name, country_code, latitude, longitude, is_active, last_seen_utc
        ) VALUES ($1, $2, $3, $4, $5, $6, $7, CURRENT_TIMESTAMP)
        ON CONFLICT (station_id) DO UPDATE SET
            station_name = COALESCE(EXCLUDED.station_name, monitoring_stations.station_name),
            country_code = COALESCE(EXCLUDED.country_code, monitoring_stations.country_code),
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            is_active = EXCLUDED.is_active,
            last_seen_utc = CURRENT_TIMESTAMP;
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            await conn.execute(sql, station_id, network_name, station_name, country_code, latitude, longitude, is_active)

    async def update_watermark(
        self,
        station_id: str,
        source_name: str,
        last_ingested_utc: datetime,
    ) -> None:
        """Update polling high-watermark for a station and source."""
        sql = """
        INSERT INTO pipeline_watermarks (
            station_id, source_name, last_ingested_timestamp_utc, updated_at_utc
        ) VALUES ($1, $2, $3, CURRENT_TIMESTAMP)
        ON CONFLICT (station_id, source_name) DO UPDATE SET
            last_ingested_timestamp_utc = EXCLUDED.last_ingested_timestamp_utc,
            updated_at_utc = CURRENT_TIMESTAMP;
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            await conn.execute(sql, station_id, source_name, last_ingested_utc)

    async def get_watermark(self, station_id: str, source_name: str) -> Optional[datetime]:
        """Fetch latest ingested watermark timestamp for a station."""
        sql = """
        SELECT last_ingested_timestamp_utc 
        FROM pipeline_watermarks 
        WHERE station_id = $1 AND source_name = $2;
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(sql, station_id, source_name)
            return row["last_ingested_timestamp_utc"] if row else None

    async def upsert_gold_mart_batch(self, gold_rows: List[Dict[str, Any]]) -> int:
        """
        Upsert a batch of Gold hourly mart records into PostgreSQL.
        """
        if not gold_rows:
            return 0

        sql = """
        INSERT INTO gold_station_hourly_mart (
            station_id, observation_hour_utc, latitude, longitude,
            matched_weather_station_id, distance_to_weather_km,
            avg_temperature_c, avg_wind_speed_mps, avg_relative_humidity_pct,
            surface_pressure_hpa, total_precipitation_mm,
            avg_pm25, avg_pm10, avg_o3, avg_no2, avg_so2, avg_co,
            aqi_value, aqi_category, dominant_pollutant, health_advisory, created_at_utc
        ) VALUES (
            $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, CURRENT_TIMESTAMP
        )
        ON CONFLICT (station_id, observation_hour_utc) DO UPDATE SET
            avg_temperature_c = EXCLUDED.avg_temperature_c,
            avg_wind_speed_mps = EXCLUDED.avg_wind_speed_mps,
            avg_relative_humidity_pct = EXCLUDED.avg_relative_humidity_pct,
            surface_pressure_hpa = EXCLUDED.surface_pressure_hpa,
            total_precipitation_mm = EXCLUDED.total_precipitation_mm,
            avg_pm25 = EXCLUDED.avg_pm25,
            avg_pm10 = EXCLUDED.avg_pm10,
            avg_o3 = EXCLUDED.avg_o3,
            avg_no2 = EXCLUDED.avg_no2,
            avg_so2 = EXCLUDED.avg_so2,
            avg_co = EXCLUDED.avg_co,
            aqi_value = EXCLUDED.aqi_value,
            aqi_category = EXCLUDED.aqi_category,
            dominant_pollutant = EXCLUDED.dominant_pollutant,
            health_advisory = EXCLUDED.health_advisory,
            created_at_utc = CURRENT_TIMESTAMP;
        """

        records_to_insert = []
        for r in gold_rows:
            raw_dt = r["observation_hour_utc"]
            if isinstance(raw_dt, str):
                obs_dt = datetime.fromisoformat(raw_dt.replace("Z", "+00:00"))
            elif isinstance(raw_dt, datetime):
                obs_dt = raw_dt if raw_dt.tzinfo is not None else raw_dt.replace(tzinfo=timezone.utc)
            else:
                obs_dt = datetime.now(timezone.utc)
            records_to_insert.append((
                r["station_id"],
                obs_dt,
                r.get("latitude"),
                r.get("longitude"),
                r.get("matched_weather_station_id"),
                r.get("distance_to_weather_km"),
                r.get("avg_temperature_c"),
                r.get("avg_wind_speed_mps"),
                r.get("avg_relative_humidity_pct"),
                r.get("surface_pressure_hpa"),
                r.get("total_precipitation_mm"),
                r.get("avg_pm25"),
                r.get("avg_pm10"),
                r.get("avg_o3"),
                r.get("avg_no2"),
                r.get("avg_so2"),
                r.get("avg_co"),
                r.get("aqi_value"),
                r.get("aqi_category"),
                r.get("dominant_pollutant"),
                r.get("health_advisory"),
            ))

        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            await conn.executemany(sql, records_to_insert)

        logger.info(f"Upserted {len(records_to_insert)} rows into gold_station_hourly_mart.")
        return len(records_to_insert)

    async def log_dead_letter_error(
        self,
        source_name: str,
        error_type: str,
        error_message: str,
        raw_payload: Dict[str, Any],
        station_id: Optional[str] = None,
    ) -> None:
        """Log quarantined error message into pipeline_dead_letter_records."""
        sql = """
        INSERT INTO pipeline_dead_letter_records (
            source_name, station_id, error_type, error_message, raw_payload, created_at_utc
        ) VALUES ($1, $2, $3, $4, $5, CURRENT_TIMESTAMP);
        """
        pool = await self.db_manager.get_pool()
        async with pool.acquire() as conn:
            await conn.execute(sql, source_name, station_id, error_type, error_message, json.dumps(raw_payload))
