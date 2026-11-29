"""Asynchronous Apache Kafka Producer for WeatherStream."""

import json
import logging
from typing import Any, Dict, List, Optional
from aiokafka import AIOKafkaProducer

from src.models.envelope import BronzeEnvelope
from src.streaming.config import KafkaConfig

logger = logging.getLogger("weatherstream.streaming.producer")


class WeatherStreamKafkaProducer:
    """Async producer responsible for serializing and streaming BronzeEnvelope events to Kafka."""

    def __init__(self, config: Optional[KafkaConfig] = None):
        self.config = config or KafkaConfig()
        self._producer: Optional[AIOKafkaProducer] = None

    async def start(self) -> None:
        """Start the underlying AIOKafkaProducer client."""
        if self._producer is None:
            self._producer = AIOKafkaProducer(
                bootstrap_servers=self.config.bootstrap_servers,
                compression_type="gzip",
                acks="all",  # Strongest durability guarantee
                enable_idempotence=True,  # Exactly-once semantics per partition
            )
            await self._producer.start()
            logger.info(f"Kafka producer connected to {self.config.bootstrap_servers}")

    async def stop(self) -> None:
        """Flush pending batches and stop producer."""
        if self._producer:
            await self._producer.stop()
            self._producer = None
            logger.info("Kafka producer stopped cleanly.")

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.stop()

    def _resolve_topic(self, source_name: str) -> str:
        """Map source_name to designated Kafka topic."""
        if "meteo" in source_name.lower():
            return self.config.topic_weather
        elif "openaq" in source_name.lower():
            return self.config.topic_air_quality
        return self.config.topic_weather

    async def publish_envelope(
        self,
        envelope: BronzeEnvelope,
        topic: Optional[str] = None,
    ) -> Any:
        """
        Publish a validated BronzeEnvelope to Kafka with station key partitioning.

        :param envelope: The validated Bronze audit envelope.
        :param topic: Target topic override.
        :return: Kafka RecordMetadata on success.
        """
        if self._producer is None:
            raise RuntimeError("Producer not started. Call start() or use 'async with' context manager.")

        target_topic = topic or self._resolve_topic(envelope.source_name)
        key_bytes = envelope.station_id.encode("utf-8")
        value_bytes = envelope.model_dump_json().encode("utf-8")

        headers = [
            ("payload_id", str(envelope.payload_id).encode("utf-8")),
            ("source_name", envelope.source_name.encode("utf-8")),
            ("ingested_at", envelope.ingested_at_utc.isoformat().encode("utf-8")),
        ]

        try:
            record_metadata = await self._producer.send_and_wait(
                topic=target_topic,
                key=key_bytes,
                value=value_bytes,
                headers=headers,
            )
            logger.debug(
                f"Published {envelope.payload_id} to {target_topic} "
                f"[Partition: {record_metadata.partition}, Offset: {record_metadata.offset}]"
            )
            return record_metadata
        except Exception as e:
            logger.error(f"Failed to publish {envelope.payload_id} to {target_topic}: {e}. Routing to DLQ.")
            await self.publish_dlq(
                payload=envelope.raw_payload,
                error_message=str(e),
                source_name=envelope.source_name,
                station_id=envelope.station_id,
            )
            raise

    async def publish_dlq(
        self,
        payload: Dict[str, Any],
        error_message: str,
        source_name: str = "unknown",
        station_id: Optional[str] = None,
    ) -> Any:
        """
        Publish unparseable or failed messages to the Dead Letter Queue topic.

        :param payload: Raw malformed dictionary or text.
        :param error_message: Exception message.
        :param source_name: Originating data source.
        :param station_id: Associated station identifier if known.
        :return: Kafka RecordMetadata.
        """
        if self._producer is None:
            raise RuntimeError("Producer not started.")

        dlq_event = {
            "source_name": source_name,
            "station_id": station_id or "UNKNOWN",
            "error_message": error_message,
            "raw_payload": payload,
        }
        value_bytes = json.dumps(dlq_event).encode("utf-8")
        key_bytes = (station_id or "DLQ").encode("utf-8")

        return await self._producer.send_and_wait(
            topic=self.config.topic_dlq,
            key=key_bytes,
            value=value_bytes,
        )
