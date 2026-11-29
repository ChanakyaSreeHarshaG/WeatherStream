"""Asynchronous Apache Kafka Consumer for WeatherStream."""

import json
import logging
from pathlib import Path
from typing import List, Optional, Tuple
from aiokafka import AIOKafkaConsumer, ConsumerRecord

from src.ingestion.landing_writer import BronzeLandingWriter
from src.models.envelope import BronzeEnvelope
from src.streaming.config import KafkaConfig

logger = logging.getLogger("weatherstream.streaming.consumer")


class WeatherStreamKafkaConsumer:
    """Async Kafka Consumer that reads BronzeEnvelope event streams and lands them to Parquet."""

    def __init__(
        self,
        config: Optional[KafkaConfig] = None,
        topics: Optional[List[str]] = None,
        landing_writer: Optional[BronzeLandingWriter] = None,
    ):
        self.config = config or KafkaConfig()
        self.topics = topics or [self.config.topic_weather, self.config.topic_air_quality]
        self.landing_writer = landing_writer or BronzeLandingWriter()
        self._consumer: Optional[AIOKafkaConsumer] = None

    async def start(self) -> None:
        """Start the AIOKafkaConsumer and subscribe to topics."""
        if self._consumer is None:
            self._consumer = AIOKafkaConsumer(
                *self.topics,
                bootstrap_servers=self.config.bootstrap_servers,
                group_id=self.config.consumer_group,
                auto_offset_reset=self.config.auto_offset_reset,
                enable_auto_commit=False,  # Enforce manual offset commit after safe landing
            )
            await self._consumer.start()
            logger.info(f"Kafka consumer subscribed to {self.topics} [Group: {self.config.consumer_group}]")

    async def stop(self) -> None:
        """Stop consumer and release partitions."""
        if self._consumer:
            await self._consumer.stop()
            self._consumer = None
            logger.info("Kafka consumer stopped cleanly.")

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.stop()

    async def poll_batch(
        self,
        max_records: Optional[int] = None,
        timeout_ms: Optional[int] = None,
    ) -> List[BronzeEnvelope]:
        """
        Poll Kafka broker for a batch of messages and deserialize into BronzeEnvelope objects.

        :param max_records: Maximum records to pull in this cycle.
        :param timeout_ms: Polling timeout in milliseconds.
        :return: List of parsed BronzeEnvelope objects.
        """
        if self._consumer is None:
            raise RuntimeError("Consumer not started. Call start() or use 'async with' context manager.")

        batch_limit = max_records or self.config.max_batch_size
        wait_ms = timeout_ms or self.config.poll_timeout_ms

        raw_messages_dict = await self._consumer.getmany(
            timeout_ms=wait_ms,
            max_records=batch_limit,
        )

        envelopes: List[BronzeEnvelope] = []
        for topic_partition, records in raw_messages_dict.items():
            for record in records:
                try:
                    payload_dict = json.loads(record.value.decode("utf-8"))
                    envelope = BronzeEnvelope.model_validate(payload_dict)
                    envelopes.append(envelope)
                except Exception as e:
                    logger.error(f"Failed to deserialize message at {topic_partition} offset {record.offset}: {e}")

        return envelopes

    async def consume_and_land_batch(
        self,
        max_records: Optional[int] = None,
        timeout_ms: Optional[int] = None,
    ) -> Tuple[int, List[Path]]:
        """
        Poll a batch from Kafka, land to date-partitioned Parquet, and commit offsets.

        :return: Tuple of (number of records landed, list of written file paths).
        """
        if self._consumer is None:
            raise RuntimeError("Consumer not started.")

        envelopes = await self.poll_batch(max_records=max_records, timeout_ms=timeout_ms)
        if not envelopes:
            return 0, []

        # 1. Land batch to disk as Snappy Parquet
        written_files = self.landing_writer.write_batch(envelopes)

        # 2. Commit offsets only after confirmed disk write
        await self._consumer.commit()
        logger.info(f"Landed {len(envelopes)} events to {len(written_files)} Parquet files and committed offsets.")

        return len(envelopes), written_files
