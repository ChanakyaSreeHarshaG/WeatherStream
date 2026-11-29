"""Kafka Streaming Tier Configuration."""

import os
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class KafkaConfig(BaseModel):
    """Configuration settings for Apache Kafka broker and topics."""

    bootstrap_servers: str = Field(
        default_factory=lambda: os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
        description="Comma-separated Kafka broker addresses.",
    )
    topic_weather: str = Field(
        default_factory=lambda: os.getenv("KAFKA_TOPIC_WEATHER_RAW", "weather.raw.stream"),
        description="Topic for raw weather observations.",
    )
    topic_air_quality: str = Field(
        default_factory=lambda: os.getenv("KAFKA_TOPIC_AIR_QUALITY_RAW", "airquality.raw.stream"),
        description="Topic for raw air quality sensor observations.",
    )
    topic_dlq: str = Field(
        default="system.dlq",
        description="Dead letter queue topic for malformed or unprocessable payloads.",
    )
    consumer_group: str = Field(
        default_factory=lambda: os.getenv("KAFKA_CONSUMER_GROUP", "weatherstream-consumer-group"),
        description="Consumer group identifier.",
    )
    auto_offset_reset: str = Field(
        default="earliest",
        description="Offset reset policy ('earliest' or 'latest').",
    )
    max_batch_size: int = Field(
        default=50,
        description="Maximum number of messages to poll in a single consumer batch.",
    )
    poll_timeout_ms: int = Field(
        default=1000,
        description="Consumer poll timeout in milliseconds.",
    )
