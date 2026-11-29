"""Pydantic V2 Schemas for OpenAQ API v3 Responses."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, field_validator


class OpenAQCoordinates(BaseModel):
    """Geographic coordinates object in OpenAQ v3."""

    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)


class OpenAQCountry(BaseModel):
    """Country metadata in OpenAQ v3."""

    id: Optional[int] = Field(None)
    code: Optional[str] = Field(None, max_length=10)
    name: Optional[str] = Field(None)


class OpenAQSensorParameter(BaseModel):
    """Pollutant parameter metadata in OpenAQ v3."""

    id: int = Field(...)
    name: str = Field(..., description="Parameter code (e.g., 'pm25', 'no2', 'o3').")
    units: str = Field(..., description="Measurement unit (e.g., 'µg/m³', 'ppm').")
    display_name: Optional[str] = Field(None, alias="displayName")


class OpenAQDateTimeInterval(BaseModel):
    """Time window interval for OpenAQ measurements."""

    utc: Optional[str] = Field(None, description="ISO-8601 UTC timestamp.")
    local: Optional[str] = Field(None, description="ISO-8601 Local timestamp.")


class OpenAQPeriod(BaseModel):
    """Measurement period description."""

    datetime_from: Optional[OpenAQDateTimeInterval] = Field(None, alias="datetimeFrom")
    datetime_to: Optional[OpenAQDateTimeInterval] = Field(None, alias="datetimeTo")


class OpenAQMeasurementItem(BaseModel):
    """Single air quality measurement reading."""

    parameter: Optional[OpenAQSensorParameter] = Field(None)
    value: float = Field(..., description="Reported pollutant concentration value.")
    sensors_id: Optional[int] = Field(None, alias="sensorsId")
    locations_id: Optional[int] = Field(None, alias="locationsId")
    datetime: Optional[Dict[str, Any]] = Field(None)
    period: Optional[OpenAQPeriod] = Field(None)
    coordinates: Optional[OpenAQCoordinates] = Field(None)
    summary: Optional[Dict[str, Any]] = Field(default_factory=dict)

    def is_physically_plausible(self) -> bool:
        """Evaluate physical plausibility based on pollutant boundaries in docs/data-quality.md."""
        if not self.parameter:
            return True
        p_name = self.parameter.name.lower()
        if p_name in ("pm25", "pm2.5"):
            return -5.0 <= self.value <= 1000.0
        elif p_name in ("pm10", "pm1.0"):
            return -5.0 <= self.value <= 2000.0
        elif p_name in ("o3", "ozone"):
            return 0.0 <= self.value <= 600.0
        elif p_name in ("no2",):
            return 0.0 <= self.value <= 1000.0
        elif p_name in ("so2",):
            return 0.0 <= self.value <= 1500.0
        elif p_name in ("co",):
            return 0.0 <= self.value <= 100.0
        return True


class OpenAQLocationItem(BaseModel):
    """Sensor monitoring station record in OpenAQ v3."""

    id: int = Field(...)
    name: Optional[str] = Field(None)
    locality: Optional[str] = Field(None)
    timezone: Optional[str] = Field(None)
    country: Optional[OpenAQCountry] = Field(None)
    coordinates: Optional[OpenAQCoordinates] = Field(None)
    sensors: Optional[List[Dict[str, Any]]] = Field(default_factory=list)


class OpenAQMeta(BaseModel):
    """Pagination and query metadata envelope."""

    name: Optional[str] = Field(None)
    website: Optional[str] = Field(None)
    page: int = Field(default=1)
    limit: int = Field(default=100)
    found: Optional[Union[int, str]] = Field(None)


class OpenAQLocationsResponse(BaseModel):
    """Response contract for /v3/locations queries."""

    meta: Optional[OpenAQMeta] = Field(None)
    results: List[OpenAQLocationItem] = Field(default_factory=list)


class OpenAQMeasurementsResponse(BaseModel):
    """Response contract for measurements / latest queries."""

    meta: Optional[OpenAQMeta] = Field(None)
    results: List[OpenAQMeasurementItem] = Field(default_factory=list)
