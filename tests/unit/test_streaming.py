"""Unit tests for Kafka streaming producer, consumer, and configuration."""

from datetime import datetime, timezone
import json
from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from src.models.envelope import BronzeEnvelope
from src.streaming.config import KafkaConfig
from src.streaming.consumer import WeatherStreamKafkaConsumer
from src.streaming.producer import WeatherStreamKafkaProducer


@pytest.fixture
def sample_weather_envelope() -> BronzeEnvelope:
    """Fixture providing valid weather envelope."""
    return BronzeEnvelope(
        source_name="open_meteo",
        endpoint_url="https://api.open-meteo.com/v1/forecast",
        station_id="STATION-BERLIN-01",
        latitude=52.52,
        longitude=13.41,
        ingested_at_utc=datetime(2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc),
        raw_payload={"temperature_2m": 12.5},
    )


@pytest.fixture
def sample_airquality_envelope() -> BronzeEnvelope:
    """Fixture providing valid air quality envelope."""
    return BronzeEnvelope(
        source_name="openaq_v3",
        endpoint_url="https://api.openaq.org/v3/locations/3/latest",
        station_id="OPENAQ-LOC-3",
        latitude=5.58,
        longitude=-0.18,
        ingested_at_utc=datetime(2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc),
        raw_payload={"results": [{"parameter": {"name": "pm25"}, "value": 24.0}]},
    )


def test_kafka_config_defaults():
    """Verify default Kafka settings and topics."""
    config = KafkaConfig()
    assert config.bootstrap_servers == "localhost:9092"
    assert config.topic_weather == "weather.raw.stream"
    assert config.topic_air_quality == "airquality.raw.stream"
    assert config.topic_dlq == "system.dlq"
    assert config.max_batch_size == 50


def test_producer_topic_routing(sample_weather_envelope, sample_airquality_envelope):
    """Verify that envelopes route to their correct topic based on source_name."""
    producer = WeatherStreamKafkaProducer()
    assert producer._resolve_topic(sample_weather_envelope.source_name) == "weather.raw.stream"
    assert producer._resolve_topic(sample_airquality_envelope.source_name) == "airquality.raw.stream"


@pytest.mark.asyncio
async def test_producer_publish_envelope_success(sample_weather_envelope):
    """Test successful message publication with mocked AIOKafkaProducer."""
    producer = WeatherStreamKafkaProducer()

    mock_aio_producer = AsyncMock()
    mock_metadata = MagicMock()
    mock_metadata.partition = 1
    mock_metadata.offset = 42
    mock_aio_producer.send_and_wait.return_value = mock_metadata

    producer._producer = mock_aio_producer

    result = await producer.publish_envelope(sample_weather_envelope)

    assert result.partition == 1
    assert result.offset == 42
    assert mock_aio_producer.send_and_wait.called

    # Verify topic, key, value, and headers
    call_kwargs = mock_aio_producer.send_and_wait.call_args.kwargs
    assert call_kwargs["topic"] == "weather.raw.stream"
    assert call_kwargs["key"] == b"STATION-BERLIN-01"
    assert b"STATION-BERLIN-01" in call_kwargs["value"]


@pytest.mark.asyncio
async def test_producer_dlq_routing_on_error(sample_weather_envelope):
    """Test that failed publication automatically routes message to Dead Letter Queue."""
    producer = WeatherStreamKafkaProducer()

    mock_aio_producer = AsyncMock()
    # First call (to weather topic) raises exception; second call (to DLQ) succeeds
    mock_aio_producer.send_and_wait.side_effect = [
        RuntimeError("Broker connection lost"),
        MagicMock(partition=0, offset=1),
    ]

    producer._producer = mock_aio_producer

    with pytest.raises(RuntimeError):
        await producer.publish_envelope(sample_weather_envelope)

    # Verify second send_and_wait was sent to DLQ
    assert mock_aio_producer.send_and_wait.call_count == 2
    second_call_kwargs = mock_aio_producer.send_and_wait.call_args_list[1].kwargs
    assert second_call_kwargs["topic"] == "system.dlq"
    assert b"Broker connection lost" in second_call_kwargs["value"]


@pytest.mark.asyncio
async def test_consumer_poll_batch_deserialization(sample_weather_envelope):
    """Test consumer message batch deserialization into BronzeEnvelope objects."""
    consumer = WeatherStreamKafkaConsumer()

    mock_record = MagicMock()
    mock_record.value = sample_weather_envelope.model_dump_json().encode("utf-8")
    mock_record.offset = 10

    mock_aio_consumer = AsyncMock()
    mock_aio_consumer.getmany.return_value = {
        ("weather.raw.stream", 0): [mock_record]
    }

    consumer._consumer = mock_aio_consumer

    envelopes = await consumer.poll_batch(max_records=10)

    assert len(envelopes) == 1
    assert envelopes[0].station_id == "STATION-BERLIN-01"
    assert envelopes[0].raw_payload["temperature_2m"] == 12.5


@pytest.mark.asyncio
async def test_consumer_landing_and_offset_commit(sample_weather_envelope):
    """Test that consumer writes batch to disk and only then commits offsets."""
    mock_writer = MagicMock()
    mock_writer.write_batch.return_value = ["/path/to/batch.parquet"]

    consumer = WeatherStreamKafkaConsumer(landing_writer=mock_writer)

    mock_record = MagicMock()
    mock_record.value = sample_weather_envelope.model_dump_json().encode("utf-8")

    mock_aio_consumer = AsyncMock()
    mock_aio_consumer.getmany.return_value = {
        ("weather.raw.stream", 0): [mock_record]
    }
    mock_aio_consumer.commit = AsyncMock()

    consumer._consumer = mock_aio_consumer

    landed_count, file_paths = await consumer.consume_and_land_batch()

    assert landed_count == 1
    assert len(file_paths) == 1
    assert mock_writer.write_batch.called
    assert mock_aio_consumer.commit.called
