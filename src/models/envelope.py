"""Bronze Layer Raw Ingestion Envelope Model."""

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, field_validator


class BronzeEnvelope(BaseModel):
    """Standard audit envelope wrapping every raw external API message entering Bronze storage."""

    payload_id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier for the ingested message payload.",
    )
    source_name: str = Field(
        ...,
        description="Originating service name (e.g., 'open_meteo', 'openaq_v3').",
        min_length=2,
    )
    endpoint_url: str = Field(
        ...,
        description="Target API URL queried for this observation.",
    )
    ingested_at_utc: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp when the record was received by the ingestion engine.",
    )
    station_id: str = Field(
        ...,
        description="Unique identifier for the weather station or air quality sensor location.",
        min_length=1,
    )
    latitude: float = Field(
        ...,
        ge=-90.0,
        le=90.0,
        description="Geographic latitude coordinate (-90 to +90).",
    )
    longitude: float = Field(
        ...,
        ge=-180.0,
        le=180.0,
        description="Geographic longitude coordinate (-180 to +180).",
    )
    raw_payload: Dict[str, Any] = Field(
        ...,
        description="Exact raw JSON dictionary returned by the source API.",
    )

    @field_validator("ingested_at_utc")
    @classmethod
    def ensure_utc(cls, v: datetime) -> datetime:
        """Ensure timestamp has explicit UTC timezone."""
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v.astimezone(timezone.utc)
