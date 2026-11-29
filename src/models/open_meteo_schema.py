"""Pydantic V2 Schemas for Open-Meteo Weather API Responses."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class OpenMeteoCurrent(BaseModel):
    """Current weather observations block from Open-Meteo."""

    time: str = Field(..., description="Timestamp in ISO-8601 string format.")
    interval: Optional[int] = Field(None, description="Observation interval in seconds.")
    temperature_2m: float = Field(
        ...,
        ge=-60.0,
        le=60.0,
        description="Air temperature at 2 meters above ground in Celsius.",
    )
    relative_humidity_2m: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Relative humidity percentage (0-100%).",
    )
    apparent_temperature: Optional[float] = Field(
        None,
        ge=-70.0,
        le=70.0,
        description="Apparent 'feels like' temperature in Celsius.",
    )
    surface_pressure: Optional[float] = Field(
        None,
        ge=850.0,
        le=1085.0,
        description="Surface atmospheric pressure in hPa.",
    )
    precipitation: float = Field(
        default=0.0,
        ge=0.0,
        le=500.0,
        description="Total precipitation accumulation in mm.",
    )
    wind_speed_10m: float = Field(
        ...,
        ge=0.0,
        le=150.0,
        description="Wind speed at 10 meters above ground in km/h or m/s.",
    )
    wind_direction_10m: Optional[float] = Field(
        None,
        ge=0.0,
        le=360.0,
        description="Wind direction in degrees (0-360).",
    )


class OpenMeteoHourly(BaseModel):
    """Hourly time-series weather block from Open-Meteo."""

    time: List[str] = Field(default_factory=list, description="Array of ISO-8601 timestamps.")
    temperature_2m: List[Optional[float]] = Field(default_factory=list)
    relative_humidity_2m: List[Optional[float]] = Field(default_factory=list)
    precipitation: List[Optional[float]] = Field(default_factory=list)
    surface_pressure: List[Optional[float]] = Field(default_factory=list)
    wind_speed_10m: List[Optional[float]] = Field(default_factory=list)


class OpenMeteoForecastResponse(BaseModel):
    """Complete response payload contract for Open-Meteo forecast API."""

    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    generationtime_ms: float = Field(..., ge=0.0)
    utc_offset_seconds: int = Field(...)
    timezone: str = Field(...)
    timezone_abbreviation: Optional[str] = Field(None)
    elevation: Optional[float] = Field(None)
    current_units: Optional[Dict[str, str]] = Field(default=None)
    current: Optional[OpenMeteoCurrent] = Field(default=None)
    hourly_units: Optional[Dict[str, str]] = Field(default=None)
    hourly: Optional[OpenMeteoHourly] = Field(default=None)

    def get_parsed_current_time_utc(self) -> Optional[datetime]:
        """Convert ISO time string to UTC datetime object."""
        if not self.current or not self.current.time:
            return None
        dt = datetime.fromisoformat(self.current.time)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
