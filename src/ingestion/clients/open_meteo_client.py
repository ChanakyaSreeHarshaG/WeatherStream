"""Async Client for Open-Meteo Weather API (Live Forecast & Historical Backfill)."""

from datetime import date
from typing import Any, Dict, List, Optional
from src.ingestion.clients.base_client import BaseAPIClient
from src.ingestion.rate_limiter import AsyncTokenBucketRateLimiter
from src.models.envelope import BronzeEnvelope
from src.models.open_meteo_schema import OpenMeteoForecastResponse

DEFAULT_HOURLY_VARIABLES: List[str] = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "surface_pressure",
    "wind_speed_10m",
    "wind_direction_10m",
    "direct_normal_irradiance",
]

DEFAULT_CURRENT_VARIABLES: List[str] = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "surface_pressure",
    "wind_speed_10m",
    "wind_direction_10m",
]


class OpenMeteoClient(BaseAPIClient):
    """Client for Open-Meteo REST endpoints (Live and Historical Archive)."""

    def __init__(
        self,
        base_url: str = "https://api.open-meteo.com/v1",
        archive_url: str = "https://archive-api.open-meteo.com/v1",
        rate_limit_per_minute: float = 120.0,
        timeout: float = 15.0,
    ):
        """
        Initialize Open-Meteo client.

        :param base_url: Live forecast endpoint.
        :param archive_url: Historical archive endpoint.
        :param rate_limit_per_minute: Maximum calls per minute (Open-Meteo allows up to 600/min).
        """
        limiter = AsyncTokenBucketRateLimiter(rate_limit=rate_limit_per_minute, time_period=60.0)
        super().__init__(
            base_url=base_url,
            rate_limiter=limiter,
            max_retries=3,
            backoff_factor=1.5,
            timeout=timeout,
        )
        self.archive_url = archive_url.rstrip("/")

    async def fetch_current_and_forecast(
        self,
        latitude: float,
        longitude: float,
        station_id: str,
        current_vars: Optional[List[str]] = None,
        hourly_vars: Optional[List[str]] = None,
    ) -> BronzeEnvelope:
        """
        Fetch near real-time weather observation and forecast.

        :param latitude: Geographic latitude.
        :param longitude: Geographic longitude.
        :param station_id: Identifier for the meteorological station.
        :return: BronzeEnvelope with validated Open-Meteo payload.
        """
        params: Dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
            "current": ",".join(current_vars or DEFAULT_CURRENT_VARIABLES),
            "hourly": ",".join(hourly_vars or DEFAULT_HOURLY_VARIABLES),
            "timezone": "UTC",
        }

        raw_data = await self.get_json("forecast", params=params)

        # Validate against Pydantic contract
        validated = OpenMeteoForecastResponse.model_validate(raw_data)

        # Wrap into Bronze Envelope
        return BronzeEnvelope(
            source_name="open_meteo",
            endpoint_url=f"{self.base_url}/forecast",
            station_id=station_id,
            latitude=latitude,
            longitude=longitude,
            raw_payload=validated.model_dump(),
        )

    async def fetch_historical_backfill(
        self,
        latitude: float,
        longitude: float,
        station_id: str,
        start_date: date,
        end_date: date,
        hourly_vars: Optional[List[str]] = None,
    ) -> BronzeEnvelope:
        """
        Fetch historical reanalysis weather data for a backfill date range.

        :param latitude: Geographic latitude.
        :param longitude: Geographic longitude.
        :param station_id: Identifier for the meteorological station.
        :param start_date: Starting date (inclusive).
        :param end_date: Ending date (inclusive).
        :return: BronzeEnvelope with historical weather records.
        """
        params: Dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "hourly": ",".join(hourly_vars or DEFAULT_HOURLY_VARIABLES),
            "timezone": "UTC",
        }

        full_url = f"{self.archive_url}/archive"
        raw_data = await self.get_json(full_url, params=params)

        validated = OpenMeteoForecastResponse.model_validate(raw_data)

        return BronzeEnvelope(
            source_name="open_meteo",
            endpoint_url=full_url,
            station_id=station_id,
            latitude=latitude,
            longitude=longitude,
            raw_payload=validated.model_dump(),
        )
