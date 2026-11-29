"""Data Access Adapter for WeatherStream Operational Dashboard."""

import asyncio
from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
from src.database.connection import DatabaseConnectionManager

logger = logging.getLogger("weatherstream.dashboard.data_loader")


class DashboardDataLoader:
    """Provides synchronous and asynchronous query interfaces for Streamlit dashboard."""

    def __init__(self, db_manager: Optional[DatabaseConnectionManager] = None):
        self.db_manager = db_manager or DatabaseConnectionManager()

    async def fetch_stations(self) -> List[Dict[str, Any]]:
        """Fetch all registered monitoring stations with coordinates."""
        sql = """
        SELECT station_id, network_name, station_name, country_code, latitude, longitude, is_active, last_seen_utc
        FROM monitoring_stations
        ORDER BY last_seen_utc DESC;
        """
        try:
            pool = await self.db_manager.get_pool()
            async with pool.acquire() as conn:
                rows = await conn.fetch(sql)
                return [dict(r) for r in rows]
        except Exception as e:
            logger.warning(f"Could not fetch monitoring stations: {e}")
            return []

    async def fetch_latest_mart_records(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Fetch recent Gold hourly mart records."""
        sql = """
        SELECT 
            station_id, observation_hour_utc, latitude, longitude,
            matched_weather_station_id, distance_to_weather_km,
            avg_temperature_c, avg_wind_speed_mps, avg_relative_humidity_pct,
            surface_pressure_hpa, total_precipitation_mm,
            avg_pm25, avg_pm10, avg_o3, avg_no2, avg_so2, avg_co,
            aqi_value, aqi_category, dominant_pollutant, health_advisory
        FROM gold_station_hourly_mart
        ORDER BY observation_hour_utc DESC
        LIMIT $1;
        """
        try:
            pool = await self.db_manager.get_pool()
            async with pool.acquire() as conn:
                rows = await conn.fetch(sql, limit)
                return [dict(r) for r in rows]
        except Exception as e:
            logger.warning(f"Could not fetch gold mart records: {e}")
            return []

    async def fetch_watermarks(self) -> List[Dict[str, Any]]:
        """Fetch pipeline ingestion watermarks."""
        sql = """
        SELECT station_id, source_name, last_ingested_timestamp_utc, updated_at_utc
        FROM pipeline_watermarks
        ORDER BY updated_at_utc DESC;
        """
        try:
            pool = await self.db_manager.get_pool()
            async with pool.acquire() as conn:
                rows = await conn.fetch(sql)
                return [dict(r) for r in rows]
        except Exception as e:
            logger.warning(f"Could not fetch pipeline watermarks: {e}")
            return []

    async def fetch_dead_letter_records(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch quarantined error records from DLQ."""
        sql = """
        SELECT error_id, source_name, station_id, error_type, error_message, raw_payload, created_at_utc
        FROM pipeline_dead_letter_records
        ORDER BY created_at_utc DESC
        LIMIT $1;
        """
        try:
            pool = await self.db_manager.get_pool()
            async with pool.acquire() as conn:
                rows = await conn.fetch(sql, limit)
                return [dict(r) for r in rows]
        except Exception as e:
            logger.warning(f"Could not fetch DLQ records: {e}")
            return []

    async def fetch_dashboard_summary(self) -> Dict[str, Any]:
        """Aggregate high-level KPIs across stations, marts, and watermarks."""
        stations = await self.fetch_stations()
        mart_records = await self.fetch_latest_mart_records(limit=10)
        watermarks = await self.fetch_watermarks()

        latest_record = mart_records[0] if mart_records else None
        active_station_count = len([s for s in stations if s.get("is_active", True)])

        return {
            "total_stations": len(stations),
            "active_stations": active_station_count,
            "latest_record": latest_record,
            "total_watermarks": len(watermarks),
            "mart_records_count": len(mart_records),
        }

    async def fetch_all_dashboard_data(self, limit: int = 100) -> Dict[str, Any]:
        """Fetch all dashboard telemetry in a single consolidated async call."""
        stations = await self.fetch_stations()
        mart_records = await self.fetch_latest_mart_records(limit=limit)
        watermarks = await self.fetch_watermarks()
        dlq_records = await self.fetch_dead_letter_records(limit=10)

        latest_record = mart_records[0] if mart_records else None
        active_station_count = len([s for s in stations if s.get("is_active", True)])

        summary = {
            "total_stations": len(stations),
            "active_stations": active_station_count,
            "latest_record": latest_record,
            "total_watermarks": len(watermarks),
            "mart_records_count": len(mart_records),
        }

        return {
            "stations": stations,
            "mart_records": mart_records,
            "watermarks": watermarks,
            "dlq_records": dlq_records,
            "summary": summary,
        }

    def load_all(self, limit: int = 100) -> Dict[str, Any]:
        """Consolidated synchronous execution for Streamlit."""
        return asyncio.run(self.fetch_all_dashboard_data(limit=limit))

    def get_dashboard_summary_sync(self) -> Dict[str, Any]:
        """Synchronous wrapper for Streamlit execution."""
        return asyncio.run(self.fetch_dashboard_summary())

    def get_mart_records_sync(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Synchronous wrapper for fetching mart records."""
        return asyncio.run(self.fetch_latest_mart_records(limit=limit))

    def get_stations_sync(self) -> List[Dict[str, Any]]:
        """Synchronous wrapper for fetching stations."""
        return asyncio.run(self.fetch_stations())
