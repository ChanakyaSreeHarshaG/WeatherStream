"""Integration tests for OpenMeteoClient and OpenAQClient using respx offline mocking."""

from datetime import date, datetime, timezone
import json
from pathlib import Path
import httpx
import pytest
import respx

from src.ingestion.clients.open_meteo_client import OpenMeteoClient
from src.ingestion.clients.openaq_client import OpenAQClient


@pytest.fixture
def open_meteo_fixture() -> dict:
    fixture_path = Path(__file__).parent.parent / "fixtures" / "open_meteo" / "forecast_sample.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def openaq_locations_fixture() -> dict:
    fixture_path = Path(__file__).parent.parent / "fixtures" / "openaq" / "locations_sample.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def openaq_measurements_fixture() -> dict:
    fixture_path = Path(__file__).parent.parent / "fixtures" / "openaq" / "measurements_sample.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ==============================================================================
# Open-Meteo Client Tests
# ==============================================================================

@pytest.mark.asyncio
@respx.mock
async def test_open_meteo_fetch_current_and_forecast(open_meteo_fixture):
    """Test fetching live weather forecast wrapped in BronzeEnvelope."""
    mock_route = respx.get("https://api.open-meteo.com/v1/forecast").mock(
        return_value=httpx.Response(200, json=open_meteo_fixture)
    )

    async with OpenMeteoClient() as client:
        envelope = await client.fetch_current_and_forecast(
            latitude=52.52,
            longitude=13.419,
            station_id="STATION-BERLIN-01",
        )

    assert mock_route.called
    assert envelope.source_name == "open_meteo"
    assert envelope.station_id == "STATION-BERLIN-01"
    assert envelope.raw_payload["current"]["temperature_2m"] == 8.4


@pytest.mark.asyncio
@respx.mock
async def test_open_meteo_fetch_historical_backfill(open_meteo_fixture):
    """Test fetching historical weather reanalysis archive."""
    mock_route = respx.get("https://archive-api.open-meteo.com/v1/archive").mock(
        return_value=httpx.Response(200, json=open_meteo_fixture)
    )

    async with OpenMeteoClient() as client:
        envelope = await client.fetch_historical_backfill(
            latitude=52.52,
            longitude=13.419,
            station_id="STATION-BERLIN-01",
            start_date=date(2026, 10, 1),
            end_date=date(2026, 10, 31),
        )

    assert mock_route.called
    assert envelope.source_name == "open_meteo"
    assert envelope.raw_payload["latitude"] == 52.52


@pytest.mark.asyncio
@respx.mock
async def test_open_meteo_transient_retry_recovery(open_meteo_fixture):
    """Test that transient HTTP 500 error is retried and succeeds on second attempt."""
    mock_route = respx.get("https://api.open-meteo.com/v1/forecast").mock(
        side_effect=[
            httpx.Response(500, text="Internal Server Error"),
            httpx.Response(200, json=open_meteo_fixture),
        ]
    )

    async with OpenMeteoClient() as client:
        envelope = await client.fetch_current_and_forecast(
            latitude=52.52,
            longitude=13.419,
            station_id="STATION-BERLIN-01",
        )

    assert mock_route.call_count == 2
    assert envelope.raw_payload["current"]["temperature_2m"] == 8.4


# ==============================================================================
# OpenAQ Client Tests
# ==============================================================================

@pytest.mark.asyncio
@respx.mock
async def test_openaq_fetch_locations(openaq_locations_fixture):
    """Test querying /v3/locations with API key header validation."""
    mock_route = respx.get("https://api.openaq.org/v3/locations").mock(
        return_value=httpx.Response(200, json=openaq_locations_fixture)
    )

    async with OpenAQClient(api_key="mock_key_123") as client:
        response = await client.fetch_locations(limit=5)

    assert mock_route.called
    # Verify X-API-Key was injected into request
    sent_request = mock_route.calls.last.request
    assert sent_request.headers.get("X-API-Key") == "mock_key_123"
    assert len(response.results) == 1
    assert response.results[0].id == 3


@pytest.mark.asyncio
@respx.mock
async def test_openaq_fetch_latest_measurements(openaq_measurements_fixture):
    """Test querying /v3/locations/{id}/latest and wrapping into BronzeEnvelope."""
    mock_route = respx.get("https://api.openaq.org/v3/locations/3/latest").mock(
        return_value=httpx.Response(200, json=openaq_measurements_fixture)
    )

    async with OpenAQClient(api_key="mock_key_123") as client:
        envelope = await client.fetch_latest_measurements(location_id=3)

    assert mock_route.called
    assert envelope.source_name == "openaq_v3"
    assert envelope.station_id == "OPENAQ-LOC-3"
    assert envelope.latitude == 5.5833
    assert envelope.longitude == -0.1833
    assert len(envelope.raw_payload["results"]) == 2


@pytest.mark.asyncio
@respx.mock
async def test_openaq_fetch_historical_sensor_hours():
    """Test querying /v3/sensors/{id}/hours for historical backfill."""
    mock_payload = {
        "meta": {"page": 1, "found": 1},
        "results": [{"value": 15.0, "datetime": "2026-10-01T12:00:00Z"}]
    }
    mock_route = respx.get("https://api.openaq.org/v3/sensors/105/hours").mock(
        return_value=httpx.Response(200, json=mock_payload)
    )

    async with OpenAQClient(api_key="mock_key_123") as client:
        envelope = await client.fetch_historical_sensor_hours(
            sensor_id=105,
            datetime_from=datetime(2026, 10, 1, 0, 0, 0, tzinfo=timezone.utc),
            datetime_to=datetime(2026, 10, 2, 0, 0, 0, tzinfo=timezone.utc),
            location_id=3,
            latitude=5.58,
            longitude=-0.18,
        )

    assert mock_route.called
    assert envelope.source_name == "openaq_v3"
    assert envelope.station_id == "OPENAQ-LOC-3-SENSOR-105"
