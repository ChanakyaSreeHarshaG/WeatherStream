# ADR 0003: Selection and Integration of Apache Kafka (KRaft Mode) as Event Streaming Tier

- **Status**: Accepted
- **Date**: 2026-11-30
- **Author**: Solution Architect & Streaming Systems Specialist (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
WeatherStream ingests asynchronous, multi-source environmental telemetry that is subject to sudden burst spikes (e.g. OpenAQ batch returns, severe weather alert bursts). Coupling API ingestors directly to disk or downstream Lakehouse transformations risks thread contention, memory bloat, and lost observations during storage outages.

---

## 2. Decision
We integrate **Apache Kafka in KRaft Mode** as the distributed, decoupled message broker tier for WeatherStream, deployed locally via Docker Compose (`docker-compose.yml`), using `aiokafka` for asynchronous Python producer/consumer pipelines.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We deployed Apache Kafka 3.8.0 in KRaft mode (single-node, zero ZooKeeper dependencies) and established three standard message topics:
1. `weather.raw.stream`: High-throughput meteorological events partitioned by `station_id`.
2. `airquality.raw.stream`: High-throughput particulate/gas events partitioned by `station_id` / `location_id`.
3. `system.dlq`: Dead Letter Queue for malformed payloads or serialization failures.

### Question 2: Why was it necessary?
Kafka decouples ingestion workers from analytical lakehouse processors. It provides backpressure absorption, at-least-once message delivery, fault tolerance, and event replayability without data loss.

### Question 3: What alternatives were considered?
1. *RabbitMQ*: Traditional message broker. Discarded because messages are deleted upon consumption, preventing event replay or multiple independent downstream analytics workers.
2. *Redis Pub/Sub*: Fast in-memory messaging. Discarded because it lacks disk persistence and replay logs, risking data loss during restarts.
3. *Direct File Writing (Batch-only)*: Inflexible and does not support real-time alerting or streaming subscriptions.
4. *Kafka with ZooKeeper*: Heavyweight, consumes $>2$ GB RAM, and requires managing two separate containers.

### Question 4: Why was this approach selected?
Apache Kafka KRaft mode requires exactly **one container**, consumes only **~350–500 MB RAM**, operates at **$0.00 cost**, and provides enterprise-standard partitioned log streaming with exact-order delivery per station.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Zero cloud billing risk ($0.00 local Docker container).
  - High throughput ($>10,000$ msg/sec).
  - Exact chronological ordering per station using key-based partitioning.
  - Manual consumer offset commit guarantees zero data loss.
- **Disadvantages**:
  - Requires Docker Desktop running locally on the workstation.

### Question 6: What files, modules, schemas, or workflows are affected?
- `docker-compose.yml`: Broker container specification and healthchecks.
- `src/streaming/config.py`: Topic and connection configurations.
- `src/streaming/producer.py`: `WeatherStreamKafkaProducer`.
- `src/streaming/consumer.py`: `WeatherStreamKafkaConsumer`.
- `requirements.txt`: Added `aiokafka>=0.11.0`.

### Question 7: How does the implementation reflect this decision?
- `WeatherStreamKafkaProducer` serializes `BronzeEnvelope` and routes by `envelope.source_name`.
- Events are partitioned by `envelope.station_id` so all telemetry from the same sensor remains strictly ordered.
- `WeatherStreamKafkaConsumer` enforces `enable_auto_commit=False`, committing consumer offsets only *after* `BronzeLandingWriter` successfully writes the batch to Snappy-compressed Parquet.

### Question 8: What future limitations or consequences should we understand?
- If scaling to a production multi-node cluster across multiple cloud machines, the broker list and replication factor ($>1$) must be updated in `docker-compose.yml`.
- Docker Desktop must be running prior to starting streaming jobs.
