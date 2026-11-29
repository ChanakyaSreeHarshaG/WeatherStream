"""Unit tests for WeatherStream Dashboard DataLoader."""

from datetime import datetime, timezone
import pytest
import pytest_asyncio
from src.dashboard.data_loader import DashboardDataLoader
from src.database.connection import DatabaseConnectionManager
from src.database.migrations import apply_migrations
from src.database.sync_service import DatabaseSyncService


@pytest_asyncio.fixture
async def db_manager():
    """Provides managed database manager connected to local container."""
    manager = DatabaseConnectionManager()
    await apply_migrations(manager)
    yield manager
    await manager.close()


@pytest.mark.asyncio
async def test_dashboard_data_loader_fetch_methods(db_manager):
    """Test data loader fetching stations, mart records, watermarks, and DLQ."""
    loader = DashboardDataLoader(db_manager)
    sync_service = DatabaseSyncService(db_manager)

    # 1. Insert station
    station_id = "test_dashboard_st_01"
    await sync_service.upsert_station(
        station_id=station_id,
        network_name="openaq",
        station_name="Dashboard Test Station",
        country_code="DE",
        latitude=52.52,
        longitude=13.405,
    )

    # 2. Insert Gold Mart row
    await sync_service.upsert_gold_mart_batch([{
        "station_id": station_id,
        "observation_hour_utc": "2026-11-30T03:00:00Z",
        "latitude": 52.52,
        "longitude": 13.405,
        "matched_weather_station_id": "test_weather_01",
        "distance_to_weather_km": 1.25,
        "avg_temperature_c": 5.0,
        "avg_wind_speed_mps": 3.2,
        "avg_relative_humidity_pct": 75.0,
        "surface_pressure_hpa": 1012.0,
        "total_precipitation_mm": 0.0,
        "avg_pm25": 12.0,
        "avg_pm10": 20.0,
        "avg_o3": 25.0,
        "avg_no2": 15.0,
        "avg_so2": 1.5,
        "avg_co": 0.2,
        "aqi_value": 50,
        "aqi_category": "Good",
        "dominant_pollutant": "pm25",
        "health_advisory": "Air quality is satisfactory.",
    }])

    # 3. Insert Watermark
    await sync_service.update_watermark(
        station_id=station_id,
        source_name="dashboard_test_source",
        last_ingested_utc=datetime.now(timezone.utc),
    )

    # Fetch and verify
    stations = await loader.fetch_stations()
    assert any(s["station_id"] == station_id for s in stations)

    mart_records = await loader.fetch_latest_mart_records(limit=10)
    assert len(mart_records) >= 1
    assert any(r["station_id"] == station_id for r in mart_records)

    watermarks = await loader.fetch_watermarks()
    assert len(watermarks) >= 1

    summary = await loader.fetch_dashboard_summary()
    assert summary["total_stations"] >= 1
    assert summary["active_stations"] >= 1
    assert summary["latest_record"] is not None


def test_dashboard_data_loader_sync_methods():
    """Verify synchronous wrappers execute without raising exceptions."""
    loader = DashboardDataLoader()
    # Test sync summary
    summary = loader.get_dashboard_summary_sync()
    assert isinstance(summary, dict)
    assert "active_stations" in summary

    # Test sync records
    records = loader.get_mart_records_sync(limit=5)
    assert isinstance(records, list)

    # Test sync stations
    stations = loader.get_stations_sync()
    assert isinstance(stations, list)


@pytest.mark.asyncio
async def test_dashboard_data_loader_fallback_on_unreachable_db():
    """Verify data loader handles unreachable connection pool gracefully without blocking."""
    class FailingConnectionManager:
        async def get_pool(self):
            raise ConnectionRefusedError("Simulated database unreachable error")

    loader = DashboardDataLoader(FailingConnectionManager())

    # Should catch exception and return empty lists / defaults immediately
    stations = await loader.fetch_stations()
    assert stations == []

    records = await loader.fetch_latest_mart_records()
    assert records == []

    watermarks = await loader.fetch_watermarks()
    assert watermarks == []

    dlq = await loader.fetch_dead_letter_records()
    assert dlq == []
