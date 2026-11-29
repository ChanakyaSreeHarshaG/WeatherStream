"""Integration test for full end-to-end lakehouse pipeline."""

import socket
import pytest
from src.streaming.pipeline_runner import run_full_lakehouse_pipeline


def is_kafka_running(host: str = "localhost", port: int = 9092) -> bool:
    """Check if Kafka broker is reachable."""
    try:
        with socket.create_connection((host, port), timeout=1.0):
            return True
    except OSError:
        return False


@pytest.mark.asyncio
@pytest.mark.skipif(not is_kafka_running(), reason="Apache Kafka broker is not reachable on localhost:9092")
async def test_run_full_lakehouse_pipeline_live():
    """Verify full execution across Ingestion, Kafka, Bronze, Silver, Gold, and PostgreSQL."""
    result = await run_full_lakehouse_pipeline(
        latitude=48.137,
        longitude=11.565,
        weather_station_id="STATION-MUNICH-TEST",
        openaq_location_id=2669,
    )

    assert result["status"] == "SUCCESS"
    assert result["bronze_records_landed"] >= 1
    assert result["silver_weather_records"] > 0
    assert result["silver_aq_records"] > 0
    assert result["gold_mart_records"] > 0
    assert result["postgres_synced_rows"] > 0
    assert result["latest_station_metrics"] is not None
    assert result["latest_station_metrics"]["station_id"] == "OPENAQ-LOC-2669"
    assert len(result["top_worst_aqi_stations"]) > 0
