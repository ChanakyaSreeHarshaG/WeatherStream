"""Unit and Integration Tests for PostgreSQL Relational Serving Tier."""

from datetime import datetime, timezone
import pytest
import pytest_asyncio
from src.database.connection import DatabaseConnectionManager
from src.database.migrations import apply_migrations
from src.database.sync_service import DatabaseSyncService
from src.database.queries import DatabaseQueryService


@pytest_asyncio.fixture
async def db_manager():
    """Provides a managed database connection manager connected to local container."""
    manager = DatabaseConnectionManager()
    await apply_migrations(manager)
    yield manager
    await manager.close()


@pytest.mark.asyncio
async def test_database_connection_defaults():
    """Verify DatabaseConnectionManager initializes with correct default configuration."""
    manager = DatabaseConnectionManager(
        host="localhost",
        port=5432,
        database="weatherstream",
        user="weatherstream_user",
        password="weatherstream_password",
    )
    assert manager.host == "localhost"
    assert manager.port == 5432
    assert manager.database == "weatherstream"
    pool = await manager.get_pool()
    assert pool is not None
    await manager.close()
    assert manager._pool is None


@pytest.mark.asyncio
async def test_apply_migrations_idempotent(db_manager):
    """Verify that apply_migrations executes cleanly and is idempotent."""
    # Running multiple times should succeed without errors due to IF NOT EXISTS
    await apply_migrations(db_manager)
    await apply_migrations(db_manager)


@pytest.mark.asyncio
async def test_upsert_station_and_watermarks(db_manager):
    """Test station upsertion and pipeline watermark tracking."""
    sync_service = DatabaseSyncService(db_manager)
    station_id = "test_station_berlin_01"
    
    # 1. Upsert station
    await sync_service.upsert_station(
        station_id=station_id,
        network_name="openaq",
        station_name="Berlin Mitte Test",
        country_code="DE",
        latitude=52.52,
        longitude=13.405,
        is_active=True,
    )
    
    # Update station details
    await sync_service.upsert_station(
        station_id=station_id,
        network_name="openaq",
        station_name="Berlin Mitte Updated",
        country_code="DE",
        latitude=52.5205,
        longitude=13.4055,
        is_active=True,
    )

    # 2. Watermark lifecycle
    source_name = "weather_pipeline"
    now_utc = datetime(2026, 11, 30, 2, 0, 0, tzinfo=timezone.utc)
    
    await sync_service.update_watermark(
        station_id=station_id,
        source_name=source_name,
        last_ingested_utc=now_utc,
    )
    
    fetched_watermark = await sync_service.get_watermark(station_id, source_name)
    assert fetched_watermark is not None
    assert fetched_watermark.year == 2026
    assert fetched_watermark.hour == 2

    # Query non-existent watermark
    missing_watermark = await sync_service.get_watermark("non_existent_station", "dummy")
    assert missing_watermark is None


@pytest.mark.asyncio
async def test_upsert_gold_mart_batch_and_queries(db_manager):
    """Test inserting Gold Mart records, conflict updates, and analytical query services."""
    sync_service = DatabaseSyncService(db_manager)
    query_service = DatabaseQueryService(db_manager)

    station_id = "test_gold_station_01"
    
    # Register station first
    await sync_service.upsert_station(
        station_id=station_id,
        network_name="openaq",
        station_name="Gold Query Test Station",
        country_code="DE",
        latitude=52.52,
        longitude=13.405,
    )

    # Test empty batch
    assert await sync_service.upsert_gold_mart_batch([]) == 0

    gold_records = [
        {
            "station_id": station_id,
            "observation_hour_utc": "2026-11-30T01:00:00Z",
            "latitude": 52.52,
            "longitude": 13.405,
            "matched_weather_station_id": "open_meteo_52.52_13.41",
            "distance_to_weather_km": 0.35,
            "avg_temperature_c": 8.5,
            "avg_wind_speed_mps": 4.2,
            "avg_relative_humidity_pct": 78.0,
            "surface_pressure_hpa": 1014.2,
            "total_precipitation_mm": 0.0,
            "avg_pm25": 14.5,
            "avg_pm10": 22.0,
            "avg_o3": 35.0,
            "avg_no2": 18.0,
            "avg_so2": 2.1,
            "avg_co": 0.3,
            "aqi_value": 56,
            "aqi_category": "Moderate",
            "dominant_pollutant": "pm25",
            "health_advisory": "Air quality is acceptable.",
        },
        {
            "station_id": station_id,
            "observation_hour_utc": datetime(2026, 11, 30, 2, 0, 0, tzinfo=timezone.utc),
            "latitude": 52.52,
            "longitude": 13.405,
            "matched_weather_station_id": "open_meteo_52.52_13.41",
            "distance_to_weather_km": 0.35,
            "avg_temperature_c": 7.9,
            "avg_wind_speed_mps": 3.8,
            "avg_relative_humidity_pct": 81.0,
            "surface_pressure_hpa": 1013.9,
            "total_precipitation_mm": 0.2,
            "avg_pm25": 18.2,
            "avg_pm10": 28.5,
            "avg_o3": 30.0,
            "avg_no2": 21.0,
            "avg_so2": 2.5,
            "avg_co": 0.4,
            "aqi_value": 64,
            "aqi_category": "Moderate",
            "dominant_pollutant": "pm25",
            "health_advisory": "Air quality is acceptable.",
        },
    ]

    inserted_count = await sync_service.upsert_gold_mart_batch(gold_records)
    assert inserted_count == 2

    # Verify query latest record
    latest = await query_service.get_latest_station_metrics(station_id)
    assert latest is not None
    assert latest["station_id"] == station_id
    assert latest["aqi_value"] == 64
    assert latest["dominant_pollutant"] == "pm25"

    # Verify top worst AQI query
    worst_stations = await query_service.get_top_worst_aqi_stations(limit=20)
    assert len(worst_stations) >= 1
    assert any(s["station_id"] == station_id for s in worst_stations)

    # Verify correlation time-series
    correlations = await query_service.get_wind_particulate_correlation_data(station_id, limit_hours=24)
    assert len(correlations) == 2
    assert correlations[0]["avg_pm25"] is not None


@pytest.mark.asyncio
async def test_dead_letter_logging(db_manager):
    """Test capturing quarantined errors into pipeline_dead_letter_records."""
    sync_service = DatabaseSyncService(db_manager)
    
    error_payload = {"raw_temperature": "corrupted_string_value"}
    await sync_service.log_dead_letter_error(
        source_name="open_meteo",
        station_id="test_corrupted_station",
        error_type="SchemaValidationError",
        error_message="Failed to parse temperature as float",
        raw_payload=error_payload,
    )

    pool = await db_manager.get_pool()
    async with pool.acquire() as conn:
        record = await conn.fetchrow(
            "SELECT * FROM pipeline_dead_letter_records WHERE station_id = $1;",
            "test_corrupted_station",
        )
        assert record is not None
        assert record["error_type"] == "SchemaValidationError"
        assert "Failed to parse" in record["error_message"]
