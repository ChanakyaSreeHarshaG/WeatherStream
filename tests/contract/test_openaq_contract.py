"""API Contract and Schema Validation Tests for OpenAQ API v3."""

import json
from pathlib import Path
import httpx
import pytest
from pydantic import ValidationError
import respx

from src.models.envelope import BronzeEnvelope
from src.models.openaq_schema import (
    OpenAQLocationsResponse,
    OpenAQMeasurementItem,
    OpenAQMeasurementsResponse,
    OpenAQSensorParameter,
)


@pytest.fixture
def openaq_locations_sample() -> dict:
    """Load valid locations fixture."""
    fixture_path = Path(__file__).parent.parent / "fixtures" / "openaq" / "locations_sample.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def openaq_measurements_sample() -> dict:
    """Load valid measurements fixture."""
    fixture_path = Path(__file__).parent.parent / "fixtures" / "openaq" / "measurements_sample.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


def test_openaq_locations_response_valid(openaq_locations_sample):
    """Test schema parsing for /v3/locations response."""
    response = OpenAQLocationsResponse.model_validate(openaq_locations_sample)
    assert response.meta is not None
    assert response.meta.found == 15000
    assert len(response.results) == 1
    loc = response.results[0]
    assert loc.id == 3
    assert loc.name == "NMA - Nima"
    assert loc.country.code == "GH"
    assert loc.coordinates.latitude == 5.5833
    assert loc.coordinates.longitude == -0.1833


def test_openaq_measurements_response_valid(openaq_measurements_sample):
    """Test schema parsing for /v3/locations/{id}/latest measurements response."""
    response = OpenAQMeasurementsResponse.model_validate(openaq_measurements_sample)
    assert response.meta.page == 1
    assert len(response.results) == 2

    pm25 = response.results[0]
    assert pm25.parameter.name == "pm25"
    assert pm25.value == 24.6
    assert pm25.is_physically_plausible() is True

    pm10 = response.results[1]
    assert pm10.parameter.name == "pm10"
    assert pm10.value == 48.2
    assert pm10.is_physically_plausible() is True


def test_openaq_physical_bounds_evaluation():
    """Verify that physical anomaly bounds flag unphysical air quality readings."""
    pm25_param = OpenAQSensorParameter(id=2, name="pm25", units="µg/m³")

    # Negative value < -5 is an anomaly
    anomalous_reading = OpenAQMeasurementItem(
        parameter=pm25_param,
        value=-50.0,
    )
    assert anomalous_reading.is_physically_plausible() is False

    # Extreme value > 1000 is an anomaly
    extreme_reading = OpenAQMeasurementItem(
        parameter=pm25_param,
        value=1500.0,
    )
    assert extreme_reading.is_physically_plausible() is False

    # Normal reading is plausible
    valid_reading = OpenAQMeasurementItem(
        parameter=pm25_param,
        value=35.5,
    )
    assert valid_reading.is_physically_plausible() is True


def test_openaq_bronze_envelope_integration(openaq_measurements_sample):
    """Verify that raw OpenAQ measurement wraps cleanly into BronzeEnvelope."""
    envelope = BronzeEnvelope(
        source_name="openaq_v3",
        endpoint_url="https://api.openaq.org/v3/locations/3/latest",
        station_id="OPENAQ-LOC-3",
        latitude=5.5833,
        longitude=-0.1833,
        raw_payload=openaq_measurements_sample,
    )

    assert envelope.source_name == "openaq_v3"
    assert envelope.station_id == "OPENAQ-LOC-3"
    assert envelope.payload_id is not None
    assert envelope.raw_payload["results"][0]["parameter"]["name"] == "pm25"


@respx.mock
def test_openaq_offline_mocked_contract(openaq_locations_sample):
    """Test simulated HTTP call to OpenAQ v3 API using respx offline mocking."""
    endpoint = "https://api.openaq.org/v3/locations/3"
    respx.get(endpoint).mock(
        return_value=httpx.Response(200, json=openaq_locations_sample)
    )

    headers = {"X-API-Key": "test_mock_key"}
    with httpx.Client() as client:
        resp = client.get(endpoint, headers=headers)
        assert resp.status_code == 200
        parsed = OpenAQLocationsResponse.model_validate(resp.json())
        assert parsed.results[0].name == "NMA - Nima"
