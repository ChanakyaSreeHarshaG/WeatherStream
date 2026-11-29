"""Unit tests for BronzeLandingWriter."""

import json
from datetime import datetime, timezone
from pathlib import Path
import pytest

from src.ingestion.landing_writer import BronzeLandingWriter
from src.models.envelope import BronzeEnvelope


@pytest.fixture
def temp_bronze_dir(tmp_path) -> Path:
    """Fixture providing isolated temporary storage directory."""
    return tmp_path / "bronze"


def test_landing_writer_single_envelope(temp_bronze_dir):
    """Verify single envelope is written to date-partitioned Parquet."""
    writer = BronzeLandingWriter(base_dir=temp_bronze_dir)

    now = datetime(2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc)
    envelope = BronzeEnvelope(
        source_name="open_meteo",
        endpoint_url="https://api.open-meteo.com/v1/forecast",
        station_id="STATION-TEST-01",
        latitude=52.52,
        longitude=13.41,
        ingested_at_utc=now,
        raw_payload={"temperature": 15.4},
    )

    written_path = writer.write_envelope(envelope)
    assert written_path.exists()
    assert "source=open_meteo" in str(written_path)
    assert "date=2026-11-30" in str(written_path)

    # Read back and inspect
    table = writer.read_landed_parquet(written_path)
    assert table.num_rows == 1
    assert table.column("station_id")[0].as_py() == "STATION-TEST-01"
    assert json.loads(table.column("raw_payload_json")[0].as_py()) == {"temperature": 15.4}


def test_landing_writer_batch_multi_source(temp_bronze_dir):
    """Verify batch writes partitioned correctly across sources and dates."""
    writer = BronzeLandingWriter(base_dir=temp_bronze_dir)

    env1 = BronzeEnvelope(
        source_name="open_meteo",
        endpoint_url="https://api.open-meteo.com/v1/forecast",
        station_id="STATION-01",
        latitude=52.52,
        longitude=13.41,
        ingested_at_utc=datetime(2026, 11, 29, 23, 0, 0, tzinfo=timezone.utc),
        raw_payload={"temp": 10},
    )

    env2 = BronzeEnvelope(
        source_name="openaq_v3",
        endpoint_url="https://api.openaq.org/v3/locations/3/latest",
        station_id="OPENAQ-03",
        latitude=5.58,
        longitude=-0.18,
        ingested_at_utc=datetime(2026, 11, 30, 1, 0, 0, tzinfo=timezone.utc),
        raw_payload={"pm25": 22.5},
    )

    paths = writer.write_batch([env1, env2])
    assert len(paths) == 2

    # Verify partition paths
    path_strs = [str(p) for p in paths]
    assert any("source=open_meteo" in p and "date=2026-11-29" in p for p in path_strs)
    assert any("source=openaq_v3" in p and "date=2026-11-30" in p for p in path_strs)


def test_landing_writer_empty_batch(temp_bronze_dir):
    """Verify empty batch returns empty list."""
    writer = BronzeLandingWriter(base_dir=temp_bronze_dir)
    assert writer.write_batch([]) == []
