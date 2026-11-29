"""Async Client for OpenAQ API v3 (Locations, Latest Telemetry & Historical Sensor Hours)."""

import os
from datetime import datetime
from typing import Any, Dict, Optional
from dotenv import load_dotenv

from src.ingestion.clients.base_client import BaseAPIClient
from src.ingestion.rate_limiter import AsyncTokenBucketRateLimiter
from src.models.envelope import BronzeEnvelope
from src.models.openaq_schema import (
    OpenAQLocationsResponse,
    OpenAQMeasurementsResponse,
)

load_dotenv()


class OpenAQClient(BaseAPIClient):
    """Client for OpenAQ v3 API with automated token bucket throttling and authentication."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.openaq.org/v3",
        rate_limit_per_minute: float = 45.0,  # Strict safeguard under 60 req/min limit
        timeout: float = 15.0,
    ):
        """
        Initialize OpenAQ v3 client.

        :param api_key: OpenAQ API key (defaults to OPENAQ_API_KEY from environment).
        :param base_url: OpenAQ v3 root URL.
        :param rate_limit_per_minute: Request ceiling per minute.
        """
        resolved_key = api_key or os.getenv("OPENAQ_API_KEY", "")
        headers = {}
        if resolved_key:
            headers["X-API-Key"] = resolved_key

        limiter = AsyncTokenBucketRateLimiter(rate_limit=rate_limit_per_minute, time_period=60.0)
        super().__init__(
            base_url=base_url,
            rate_limiter=limiter,
            max_retries=3,
            backoff_factor=2.0,
            timeout=timeout,
            default_headers=headers,
        )

    async def fetch_locations(
        self,
        limit: int = 10,
        page: int = 1,
        country_code: Optional[str] = None,
    ) -> OpenAQLocationsResponse:
        """
        Fetch registered air quality monitoring stations.

        :param limit: Number of locations per page (max 100).
        :param page: Page number.
        :param country_code: Optional ISO country code filter.
        :return: Validated OpenAQLocationsResponse.
        """
        params: Dict[str, Any] = {"limit": limit, "page": page}
        if country_code:
            params["countries_id"] = country_code

        raw_data = await self.get_json("locations", params=params)
        return OpenAQLocationsResponse.model_validate(raw_data)

    async def fetch_latest_measurements(
        self,
        location_id: int,
        station_id: Optional[str] = None,
        latitude: float = 0.0,
        longitude: float = 0.0,
    ) -> BronzeEnvelope:
        """
        Fetch near real-time air quality measurements for a location.

        :param location_id: OpenAQ numeric location identifier.
        :param station_id: Optional station code (defaults to OPENAQ-LOC-{id}).
        :param latitude: Known latitude for audit envelope.
        :param longitude: Known longitude for audit envelope.
        :return: BronzeEnvelope with latest pollutant measurements.
        """
        endpoint = f"locations/{location_id}/latest"
        raw_data = await self.get_json(endpoint)

        # In OpenAQ v3, /latest returns sensorsId. Enrich with parameter details from sensor registry if needed
        results = raw_data.get("results", [])
        if results and any(not r.get("parameter") for r in results):
            try:
                sensors_resp = await self.get_json(f"locations/{location_id}/sensors")
                sensor_map = {s["id"]: s.get("parameter") for s in sensors_resp.get("results", []) if "id" in s}
                for r in results:
                    s_id = r.get("sensorsId")
                    if s_id in sensor_map and not r.get("parameter"):
                        r["parameter"] = sensor_map[s_id]
            except Exception as exc:
                self.logger.warning(f"Could not enrich sensor parameters for location {location_id}: {exc}")

        validated = OpenAQMeasurementsResponse.model_validate(raw_data)

        # Extract coordinates from results if not provided
        lat, lon = latitude, longitude
        if validated.results and validated.results[0].coordinates:
            lat = validated.results[0].coordinates.latitude
            lon = validated.results[0].coordinates.longitude

        st_id = station_id or f"OPENAQ-LOC-{location_id}"

        return BronzeEnvelope(
            source_name="openaq_v3",
            endpoint_url=f"{self.base_url}/{endpoint}",
            station_id=st_id,
            latitude=lat,
            longitude=lon,
            raw_payload=validated.model_dump(),
        )

    async def fetch_historical_sensor_hours(
        self,
        sensor_id: int,
        datetime_from: datetime,
        datetime_to: datetime,
        location_id: int,
        latitude: float = 0.0,
        longitude: float = 0.0,
    ) -> BronzeEnvelope:
        """
        Fetch historical hourly measurements for a specific sensor.

        :param sensor_id: Numeric sensor ID.
        :param datetime_from: Start timestamp.
        :param datetime_to: End timestamp.
        :param location_id: Associated location ID.
        :return: BronzeEnvelope containing historical measurements.
        """
        endpoint = f"sensors/{sensor_id}/hours"
        params = {
            "datetime_from": datetime_from.isoformat(),
            "datetime_to": datetime_to.isoformat(),
            "limit": 1000,
        }
        raw_data = await self.get_json(endpoint, params=params)

        return BronzeEnvelope(
            source_name="openaq_v3",
            endpoint_url=f"{self.base_url}/{endpoint}",
            station_id=f"OPENAQ-LOC-{location_id}-SENSOR-{sensor_id}",
            latitude=latitude,
            longitude=longitude,
            raw_payload=raw_data,
        )
