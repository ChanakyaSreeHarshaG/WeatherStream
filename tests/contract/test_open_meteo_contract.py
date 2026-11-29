"""API Contract and Schema Validation Tests for Open-Meteo Weather API."""

import json
from pathlib import Path
import httpx
import pytest
from pydantic import ValidationError
import respx

from src.models.envelope import BronzeEnvelope
from src.models.open_meteo_schema import (
    OpenMeteoCurrent,
    OpenMeteoForecastResponse,
)


@pytest.fixture
def open_meteo_sample_dict() -> dict:
    """Load valid fixture from JSON file."""
    fixture_path = Path(__file__).parent.parent / "fixtures" / "open_meteo" / "forecast_sample.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


def test_open_meteo_forecast_response_valid(open_meteo_sample_dict):
    """Test successful schema deserialization of valid Open-Meteo forecast payload."""
    response = OpenMeteoForecastResponse.model_validate(open_meteo_sample_dict)
    assert response.latitude == 52.52
    assert response.longitude == 13.419
    assert response.current is not None
    assert response.current.temperature_2m == 8.4
    assert response.current.relative_humidity_2m == 82.0
    assert response.current.wind_speed_10m == 14.2
    assert response.hourly is not None
    assert len(response.hourly.temperature_2m) == 3


def test_open_meteo_physical_bounds_validation():
    """Verify that unphysical meteorological values trigger Pydantic validation errors."""
    # Temperature > 60°C must fail
    with pytest.raises(ValidationError):
        OpenMeteoCurrent(
            time="2026-11-30T00:00",
            temperature_2m=75.0,  # Unphysical
            relative_humidity_2m=50.0,
            wind_speed_10m=10.0,
        )

    # Relative humidity > 100% must fail
    with pytest.raises(ValidationError):
        OpenMeteoCurrent(
            time="2026-11-30T00:00",
            temperature_2m=20.0,
            relative_humidity_2m=120.0,  # Out of bounds
            wind_speed_10m=10.0,
        )

    # Negative wind speed must fail
    with pytest.raises(ValidationError):
        OpenMeteoCurrent(
            time="2026-11-30T00:00",
            temperature_2m=20.0,
            relative_humidity_2m=50.0,
            wind_speed_10m=-5.0,  # Impossible
        )


def test_open_meteo_bronze_envelope_integration(open_meteo_sample_dict):
    """Verify that raw Open-Meteo payload wraps cleanly into BronzeEnvelope."""
    envelope = BronzeEnvelope(
        source_name="open_meteo",
        endpoint_url="https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.419",
        station_id="STATION-BERLIN-01",
        latitude=52.52,
        longitude=13.419,
        raw_payload=open_meteo_sample_dict,
    )

    assert envelope.source_name == "open_meteo"
    assert envelope.station_id == "STATION-BERLIN-01"
    assert envelope.payload_id is not None
    assert envelope.ingested_at_utc.tzinfo is not None
    assert envelope.raw_payload["current"]["temperature_2m"] == 8.4


@respx.mock
def test_open_meteo_offline_mocked_contract(open_meteo_sample_dict):
    """Test simulated HTTP call to Open-Meteo API using respx offline mocking."""
    endpoint = "https://api.open-meteo.com/v1/forecast"
    respx.get(endpoint).mock(
        return_value=httpx.Response(200, json=open_meteo_sample_dict)
    )

    with httpx.Client() as client:
        resp = client.get(endpoint, params={"latitude": 52.52, "longitude": 13.419})
        assert resp.status_code == 200
        parsed = OpenMeteoForecastResponse.model_validate(resp.json())
        assert parsed.current.temperature_2m == 8.4
