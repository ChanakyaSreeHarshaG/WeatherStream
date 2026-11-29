"""Unit tests for SilverDataCleaner transformation engine."""

from datetime import datetime, timezone
from pathlib import Path
import pyarrow.parquet as pq
import pytest

from src.transformers.silver_cleaner import SilverDataCleaner


@pytest.fixture
def temp_silver_dir(tmp_path) -> Path:
    """Fixture providing isolated temporary storage directory."""
    return tmp_path / "silver"


def test_generate_hash_id():
    """Verify deterministic SHA-256 hash generation."""
    hash1 = SilverDataCleaner.generate_hash_id("STATION-01", "2026-11-30T00:00:00Z")
    hash2 = SilverDataCleaner.generate_hash_id("STATION-01", "2026-11-30T00:00:00Z")
    hash3 = SilverDataCleaner.generate_hash_id("STATION-02", "2026-11-30T00:00:00Z")

    assert hash1 == hash2
    assert hash1 != hash3
    assert len(hash1) == 64


def test_normalize_timestamp():
    """Verify ISO UTC timestamp standardization."""
    ts1 = SilverDataCleaner.normalize_timestamp("2026-11-30T02:00:00Z")
    assert "+00:00" in ts1 or ts1.endswith("Z")

    dt_naive = datetime(2026, 11, 30, 2, 0, 0)
    ts2 = SilverDataCleaner.normalize_timestamp(dt_naive)
    assert "+00:00" in ts2


def test_convert_gas_units_ideal_gas_law():
    """Verify Ideal Gas Law molecular conversions."""
    # NO2: 10 ppb at standard conditions -> 10 * 46.01 / 24.45 = ~18.818 ug/m3
    val_no2, unit_no2 = SilverDataCleaner.convert_gas_units("no2", 10.0, "ppb")
    assert unit_no2 == "µg/m³"
    assert 18.8 <= val_no2 <= 18.85

    # CO: 1 ppm -> 1000 ppb * 28.01 / 24.45 = ~1145.6 ug/m3 = ~1.146 mg/m3
    val_co, unit_co = SilverDataCleaner.convert_gas_units("co", 1.0, "ppm")
    assert unit_co == "mg/m3"
    assert 1.14 <= val_co <= 1.15

    # Already ug/m3 remains untouched
    val_pm, unit_pm = SilverDataCleaner.convert_gas_units("pm25", 25.4, "µg/m³")
    assert val_pm == 25.4
    assert unit_pm == "µg/m³"


def test_clean_weather_record():
    """Verify weather cleansing, unit conversion (km/h to m/s), and bounds checks."""
    raw_envelope = {
        "station_id": "STATION-BERLIN-01",
        "latitude": 52.52001,
        "longitude": 13.41999,
        "ingested_at_utc": "2026-11-30T02:00:00Z",
        "raw_payload": {
            "current": {
                "time": "2026-11-30T02:00",
                "temperature_2m": 15.0,
                "relative_humidity_2m": 105.0,  # Slightly above 100 -> clamped
                "wind_speed_10m": 18.0,  # 18 km/h = 5.0 m/s
                "surface_pressure": 1013.2,
                "precipitation": 0.0,
            }
        }
    }

    cleaned = SilverDataCleaner.clean_weather_record(raw_envelope)
    assert len(cleaned) == 1
    row = cleaned[0]

    assert row["station_id"] == "STATION-BERLIN-01"
    assert row["temperature_celsius"] == 15.0
    assert row["relative_humidity_pct"] == 100.0  # Clamped
    assert row["wind_speed_mps"] == 5.0  # 18 / 3.6 = 5.0
    assert row["data_quality_flag"] == "CLAMPED_HUMIDITY"
    assert len(row["observation_id"]) == 64


def test_clean_air_quality_sensor_physics():
    """Verify optical sensor baseline clamping and anomaly flagging."""
    raw_envelope = {
        "station_id": "OPENAQ-LOC-3",
        "latitude": 5.5833,
        "longitude": -0.1833,
        "ingested_at_utc": "2026-11-30T02:00:00Z",
        "raw_payload": {
            "results": [
                # 1. Normal reading
                {"parameter": {"name": "pm25", "units": "µg/m³"}, "value": 24.5},
                # 2. Minor negative baseline drift -> clamped to 0.0
                {"parameter": {"name": "pm25", "units": "µg/m³"}, "value": -2.8},
                # 3. Severe negative malfunction -> rejected
                {"parameter": {"name": "pm25", "units": "µg/m³"}, "value": -15.0},
            ]
        }
    }

    cleaned = SilverDataCleaner.clean_air_quality_record(raw_envelope)
    assert len(cleaned) == 3

    assert cleaned[0]["measured_value"] == 24.5
    assert cleaned[0]["data_quality_flag"] == "VALID"

    assert cleaned[1]["measured_value"] == 0.0
    assert cleaned[1]["data_quality_flag"] == "NEGATIVE_BASELINE_CLAMPED"

    assert cleaned[2]["measured_value"] == -15.0
    assert cleaned[2]["data_quality_flag"] == "MALFUNCTION_REJECTED"


def test_save_silver_records_deduplication(temp_silver_dir):
    """Verify deduplication and partitioned Parquet writing."""
    cleaner = SilverDataCleaner(silver_base_dir=temp_silver_dir)

    row1 = {
        "observation_id": "hash_abc_1",
        "station_id": "STATION-01",
        "observation_timestamp_utc": "2026-11-30T02:00:00+00:00",
        "temperature_celsius": 12.0,
    }

    # Duplicate observation arriving with updated temperature
    row2 = {
        "observation_id": "hash_abc_1",
        "station_id": "STATION-01",
        "observation_timestamp_utc": "2026-11-30T02:00:00+00:00",
        "temperature_celsius": 12.5,
    }

    paths = cleaner.save_silver_records("weather", [row1, row2])
    assert len(paths) == 1
    assert paths[0].exists()

    # Read back and verify exactly 1 unique record preserved (with latest value 12.5)
    table = pq.read_table(paths[0])
    assert table.num_rows == 1
    assert table.column("temperature_celsius")[0].as_py() == 12.5
