"""Unit tests for Gold Layer spatial joining, AQI modeling, and analytical marts."""

from pathlib import Path
import pyarrow.parquet as pq
import pytest

from src.transformers.aqi_calculator import AQICalculator
from src.transformers.gold_aggregator import GoldAggregator
from src.transformers.spatial_joiner import SpatialJoiner


@pytest.fixture
def temp_gold_dir(tmp_path) -> Path:
    """Fixture providing isolated temporary storage directory."""
    return tmp_path / "gold"


# ==============================================================================
# Spatial Joiner Tests
# ==============================================================================

def test_haversine_distance_known_points():
    """Verify Haversine distance accuracy against known geographic coordinates."""
    # Berlin (52.52, 13.405) to Potsdam (52.39, 13.06) is ~27.5 km
    dist = SpatialJoiner.haversine_distance(52.52, 13.405, 52.39, 13.06)
    assert 26.0 <= dist <= 29.0

    # Distance between identical points is 0.0
    assert SpatialJoiner.haversine_distance(52.52, 13.405, 52.52, 13.405) == 0.0


def test_find_nearest_station():
    """Verify nearest station resolution and radius filtering."""
    candidates = {
        "W-BERLIN": (52.52, 13.405),
        "W-POTSDAM": (52.39, 13.06),
        "W-PARIS": (48.8566, 2.3522),
    }

    # Point near Berlin should resolve to W-BERLIN
    nearest = SpatialJoiner.find_nearest_station(52.51, 13.40, candidates, max_distance_km=25.0)
    assert nearest is not None
    assert nearest[0] == "W-BERLIN"
    assert nearest[1] < 5.0

    # Point far away (>50 km) with strict radius should return None
    nearest_far = SpatialJoiner.find_nearest_station(50.0, 10.0, candidates, max_distance_km=10.0)
    assert nearest_far is None


# ==============================================================================
# AQI Calculator Tests
# ==============================================================================

def test_aqi_calculator_sub_indices():
    """Verify official US EPA piecewise linear AQI values."""
    # PM2.5 = 10.0 ug/m3 -> Good (AQI <= 50)
    aqi_good = AQICalculator.calculate_sub_aqi("pm25", 10.0)
    assert 40 <= aqi_good <= 45

    # PM2.5 = 25.0 ug/m3 -> Moderate (51 <= AQI <= 100)
    aqi_mod = AQICalculator.calculate_sub_aqi("pm25", 25.0)
    assert 75 <= aqi_mod <= 82

    # PM2.5 = 45.0 ug/m3 -> Unhealthy for Sensitive Groups (101 <= AQI <= 150)
    aqi_sens = AQICalculator.calculate_sub_aqi("pm25", 45.0)
    assert 120 <= aqi_sens <= 130


def test_aqi_calculator_composite_overall():
    """Verify composite AQI and dominant pollutant selection."""
    concentrations = {
        "pm25": 45.0,  # AQI ~124
        "pm10": 30.0,  # AQI ~28
        "o3": 50.0,    # AQI ~24
    }
    result = AQICalculator.calculate_overall_aqi(concentrations)

    assert result["overall_aqi"] is not None
    assert result["dominant_pollutant"] == "pm25"
    assert result["aqi_category"] == "Unhealthy for Sensitive Groups"
    assert "sensitive groups" in result["health_advisory"].lower()


def test_aqi_calculator_empty_data():
    """Verify graceful handling when no valid pollutant measurements are available."""
    result = AQICalculator.calculate_overall_aqi({})
    assert result["overall_aqi"] is None
    assert result["aqi_category"] == "Insufficient Data"


# ==============================================================================
# Gold Aggregator Tests
# ==============================================================================

def test_gold_aggregator_hourly_mart(temp_gold_dir):
    """Verify full end-to-end Gold analytical mart synthesis."""
    aggregator = GoldAggregator(gold_base_dir=temp_gold_dir)

    weather_records = [
        {
            "station_id": "STATION-BERLIN-01",
            "observation_timestamp_utc": "2026-11-30T02:15:00+00:00",
            "latitude": 52.52,
            "longitude": 13.419,
            "temperature_celsius": 12.0,
            "wind_speed_mps": 4.5,
            "relative_humidity_pct": 75.0,
            "surface_pressure_hpa": 1013.0,
            "precipitation_mm": 0.0,
        }
    ]

    air_quality_records = [
        {
            "station_id": "OPENAQ-LOC-3",
            "measurement_timestamp_utc": "2026-11-30T02:10:00+00:00",
            "latitude": 52.525,  # Close to Berlin station
            "longitude": 13.420,
            "parameter_name": "pm25",
            "measured_value": 22.0,
            "data_quality_flag": "VALID",
        },
        {
            "station_id": "OPENAQ-LOC-3",
            "measurement_timestamp_utc": "2026-11-30T02:25:00+00:00",
            "latitude": 52.525,
            "longitude": 13.420,
            "parameter_name": "pm10",
            "measured_value": 40.0,
            "data_quality_flag": "VALID",
        },
    ]

    gold_rows = aggregator.build_hourly_mart(weather_records, air_quality_records, max_distance_km=25.0)

    assert len(gold_rows) == 1
    row = gold_rows[0]

    assert row["station_id"] == "OPENAQ-LOC-3"
    assert row["matched_weather_station_id"] == "STATION-BERLIN-01"
    assert row["distance_to_weather_km"] is not None
    assert row["distance_to_weather_km"] < 2.0  # Under 2 km away
    assert row["avg_temperature_c"] == 12.0
    assert row["avg_wind_speed_mps"] == 4.5
    assert row["avg_pm25"] == 22.0
    assert row["avg_pm10"] == 40.0
    assert row["aqi_value"] is not None
    assert row["aqi_category"] in ("Good", "Moderate")

    # Verify Parquet saving
    paths = aggregator.save_gold_hourly_mart(gold_rows)
    assert len(paths) == 1
    assert paths[0].exists()

    # Read back and inspect
    table = pq.read_table(paths[0])
    assert table.num_rows == 1
    assert table.column("station_id")[0].as_py() == "OPENAQ-LOC-3"
