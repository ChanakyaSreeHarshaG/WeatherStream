# Everything About WeatherStream: The Complete Production & Interview Master Guide 🌤️📊

---

## 1. Executive Summary & Project Elevator Pitch

### What is WeatherStream?
**WeatherStream** is an end-to-end, production-grade real-time and historical Data Engineering Lakehouse platform. It ingests, streams, cleanses, harmonizes, and serves multi-source meteorological (weather dynamics) and atmospheric air quality telemetry across major metropolitan hubs (specialized for India's National Clean Air Programme / CPCB stations and global Open-Meteo grids).

### The Core Business & Engineering Problem
Meteorological conditions (temperature, humidity, wind velocity, planetary boundary layer height, solar radiation) directly govern how particulate and gaseous pollutants disperse or accumulate in ambient air. However:
1. **Disparate Systems & Schemas**: Weather observations and air pollution monitors operate under completely different governmental networks, update cadences, spatial resolutions, and data formats.
2. **Missing Spatial Linkages**: Air quality sensors are fixed in physical locations (e.g., Anand Vihar, New Delhi), while weather stations may be positioned tens of kilometers away or on a meteorological grid.
3. **Sensor Drift & Dirty Telemetry**: Raw sensor feeds frequently emit negative values, physical outliers, or report in mismatched scientific units ($ppm$, $ppb$, $\mu g/m^3$, $mg/m^3$).
4. **Lakehouse Governance & Cost Constraints**: Organizations require sub-hourly streaming capabilities alongside historical analytical depth without incurring crippling cloud infrastructure bills.

### The Solution
WeatherStream solves this by implementing an enterprise **Medallion Architecture (Bronze $\rightarrow$ Silver $\rightarrow$ Gold)** combining:
- **Streaming Decoupling**: Apache Kafka (KRaft mode) buffering high-throughput events.
- **Contract Enforcement & Auditability**: Pydantic v2 schemas and raw immutable Bronze audit envelopes.
- **Harmonization & Physics Calibration**: Polars & PySpark converting chemical units via the Ideal Gas Law and clamping sensor anomalies.
- **Spatio-Temporal Aggregation**: Haversine Great-Circle distance joins within a 50 km radius and multi-pollutant US EPA Air Quality Index (AQI) calculations.
- **Dual Analytical & Transactional Serving**: DuckDB / Delta Lake for high-performance OLAP and PostgreSQL 16 (via `asyncpg`) for sub-second dashboard endpoints.
- **Visual Intelligence**: An interactive Streamlit dashboard featuring multi-page operational monitoring, Plotly visual analytics, and live/demo fallback providers.
- **Strict \$0.00 Cost Footprint**: Engineered entirely on free-tier APIs (Open-Meteo and OpenAQ v3) and containerized local infrastructure.

---

## 2. Architectural Blueprint & Data Lifecycle

```mermaid
flowchart TD
    subgraph SOURCETIER["1. External Data Sources (Free Tiers)"]
        OM["Open-Meteo Weather API<br/>(Global Forecast & Reanalysis)"]
        OA["OpenAQ REST API v3<br/>(Global Sensor Monitors)"]
    end

    subgraph INGESTIONTIER["2. Asynchronous Ingestion Engine"]
        RL["Async Token Bucket Rate Limiter<br/>(Throttling & 429 Prevention)"]
        HC["BaseAPIClient (HTTPX)<br/>(Connection Pooling & Exponential Backoff)"]
        PV["Pydantic v2 Contract Validation<br/>(Gate 1 Pre-Ingestion Guard)"]
    end

    subgraph STREAMINGTIER["3. Event Streaming Tier (Kafka KRaft)"]
        KP["AIOKafkaProducer<br/>(acks=all, Idempotent, Partition Key: station_id)"]
        TK1["Topic: weather.raw.stream"]
        TK2["Topic: airquality.raw.stream"]
        TK3["Topic: system.dlq"]
        KC["AIOKafkaConsumer<br/>(Manual Commit after Safe Disk Write)"]
    end

    subgraph MEDALLIONTIER["4. Medallion Lakehouse Storage"]
        BRONZE["Bronze Layer (Parquet)<br/>source=*/date=*<br/>Immutable Audit Envelope"]
        SILVER["Silver Layer (Parquet / Delta)<br/>Normalized Units (ug/m3, m/s, °C)<br/>Deterministic Hash Primary Keys"]
        GOLD["Gold Layer (Parquet / Delta)<br/>Hourly Spatio-Temporal Marts<br/>US EPA AQI & Health Advisories"]
    end

    subgraph SERVINGTIER["5. Relational & Operational Serving (PostgreSQL 16)"]
        PG_STAT["monitoring_stations<br/>(Registry & Geographic Coords)"]
        PG_WM["pipeline_watermarks<br/>(Checkpointing & State Tracking)"]
        PG_MART["gold_station_hourly_mart<br/>(Indexed Analytical Query Endpoint)"]
        PG_DLQ["pipeline_dead_letter_records<br/>(Forensic JSONB Quarantine)"]
    end

    subgraph CLOUDTIER["6. Databricks Lakehouse Integration"]
        DBX["Databricks Community Edition<br/>(Apache Spark 3.5+, Delta Lake 3.0, PySpark MERGE INTO)"]
    end

    subgraph DASHBOARDTIER["7. Visual Intelligence Dashboard (Streamlit & Plotly)"]
        ST_APP["Streamlit Web Application<br/>(Dark Navy UI, Multi-Page Analytics)"]
        ST_PROV["Provider Abstraction<br/>(Live PostgreSQL with Automatic Demo Fallback)"]
    end

    OM --> HC
    OA --> HC
    RL --> HC
    HC --> PV
    PV --> KP
    PV -.->|Schema Rejection| TK3

    KP -->|Key: station_id| TK1
    KP -->|Key: station_id| TK2
    KP -.->|Publish Failure| TK3

    TK1 --> KC
    TK2 --> KC
    KC --> BRONZE

    BRONZE -->|Silver Cleansing & Calibration| SILVER
    SILVER -->|Haversine Spatial Join & EPA AQI| GOLD

    GOLD -->|DatabaseSyncService| PG_MART
    SILVER -->|Station Registration| PG_STAT
    HC <-->|Check & Update Watermarks| PG_WM
    TK3 -->|DLQ Ingestion| PG_DLQ

    GOLD -.->|Mounted Cloud Sync| DBX
    PG_MART --> ST_PROV
    ST_PROV --> ST_APP
```

---

## 3. Deep-Dive: Tools, Technologies & Protocols (WHY & HOW)

### 3.1 JSON (JavaScript Object Notation)
- **Why we used it:**
  - **API Interoperability**: Both Open-Meteo and OpenAQ v3 publish REST APIs returning JSON payloads. JSON is human-readable, schema-flexible, and the universal standard for web transmission.
  - **Kafka Ingestion Decoupling**: Upstream sensor APIs introduce schema drift (e.g., OpenAQ v3 occasionally changes sensor nesting or returns different parameter arrays). Serializing the raw payload inside a JSON envelope (`BronzeEnvelope.raw_payload`) guarantees that **the ingestion broker never crashes due to unexpected external API changes**.
  - **PostgreSQL JSONB Forensics**: In our Dead Letter Queue table (`pipeline_dead_letter_records`), raw failed payloads are preserved in PostgreSQL's native binary JSON format (`JSONB`). This allows relational indexing, schema-less payload inspection, and re-processing.
- **How we used it:**
  - Standardized as the value payload format in `AIOKafkaProducer` via `envelope.model_dump_json().encode("utf-8")`.
  - Serialized into Bronze Parquet files inside the `raw_payload_json` column via `json.dumps(e.raw_payload)` to retain full forensic provenance without rigid Bronze schemas.

### 3.2 Apache Kafka 3.8.0 in KRaft Mode
- **Why we used it:**
  - **Event Decoupling & Buffering**: Ingestion workers and transformation engines operate at different speeds. Kafka buffers incoming traffic spikes (e.g., sudden sensor dumps or backfill runs) so downstream transformers are never overwhelmed.
  - **KRaft Mode (Kafka Raft Metadata Mode)**: Traditional Kafka required Apache ZooKeeper, which introduced operational complexity, high memory usage, and split-brain risks. KRaft runs consensus directly within Kafka brokers, eliminating ZooKeeper entirely, cutting memory overhead by over 50%, and enabling single-node local execution.
  - **Fault Tolerance & Durability**: Even in a single-node setup, Kafka guarantees durable append-only commit logs.
- **How we used it:**
  - Deployed via Docker Compose (`apache/kafka:3.8.0`) listening on port 9092.
  - Partitioned topics (`weather.raw.stream`, `airquality.raw.stream`, `system.dlq`) configured with 3 partitions and a 7-day / 1GB retention cap (`KAFKA_LOG_RETENTION_HOURS: 168`).

### 3.3 AIOKafka (Async Producer & Consumer)
- **Why we used it:**
  - Python's standard `kafka-python` library is synchronous and blocking. Under high sensor concurrency, blocking I/O starves the event loop. `aiokafka` runs natively on Python's `asyncio` loop for ultra-high throughput.
- **How we used it:**
  - **Producer Guarantees**:
    - `acks="all"`: Ensures all in-sync replicas acknowledge message receipt before returning success.
    - `enable_idempotence=True`: Enforces exactly-once delivery per partition, preventing duplicate messages caused by transient network retries.
    - `compression_type="gzip"`: Minimizes network bandwidth and message queue storage footprint.
    - **Station-Key Partitioning**: Produced records use `key=envelope.station_id.encode("utf-8")`. In Kafka, all records with the same partition key hash to the exact same partition, **guaranteeing strict temporal ordering** for every individual sensor station.
  - **Consumer Guarantees**:
    - `enable_auto_commit=False`: We explicitly turned off auto-commit. Offsets are committed **manually and exclusively AFTER** the batch of records has been durably written to Parquet storage on disk. This delivers a robust **At-Least-Once Processing Guarantee** with zero data loss on crashes.

### 3.4 Apache Parquet with Snappy Compression
- **Why we used it:**
  - **Columnar vs Row-Oriented**: JSON and CSV are row-oriented text files. Reading 1 column requires scanning the entire file. Parquet is columnar: queries selecting only `temperature_celsius` or `avg_pm25` scan only the byte offsets for those specific columns.
  - **Storage & I/O Reduction**: Parquet uses dictionary encoding, run-length encoding (RLE), and Snappy compression, typically achieving a **75% to 90% reduction in file size** compared to raw JSON.
  - **Embedded Schema & Types**: Parquet files embed their own Arrow schema and metadata, eliminating ambiguity over date/time and numerical precisions.
- **How we used it:**
  - In `BronzeLandingWriter`, `SilverDataCleaner`, and `GoldAggregator`, PyArrow (`pyarrow.parquet.write_table`) writes tables using `compression="snappy"`.
  - Partitioned hierarchically on disk:
    - Bronze: `data/bronze/source={source_name}/date={YYYY-MM-DD}/batch_{uuid}.parquet`
    - Silver: `data/silver/{domain}/date={YYYY-MM-DD}/silver_{uuid}.parquet`
    - Gold: `data/gold/hourly_mart/date={YYYY-MM-DD}/gold_{uuid}.parquet`

### 3.5 Delta Lake & ACID Lakehouse
- **Why we used it:**
  - Plain Parquet files do not support ACID transactions (concurrent reads/writes can read partial or corrupted data). Delta Lake adds an ACID transaction log (`_delta_log/`) on top of Parquet files.
  - **Time Travel**: Allows querying historical snapshots of data for reproducible model training and auditing.
  - **Schema Enforcement & Evolution**: Prevents bad columns from corrupting production tables while allowing backward-compatible schema changes.
- **How we used it:**
  - Implemented in Databricks PySpark notebooks (`notebooks/databricks/01_bronze_to_silver_lakehouse.py` and `02_silver_to_gold_marts.py`).
  - Utilized `DeltaTable.forPath(spark, path).alias("target").merge(...)` to perform idempotent upserts based on unique hash keys.

### 3.6 Polars & DuckDB
- **Why we used them:**
  - **Polars**: Written in Rust, Polars leverages Apache Arrow memory format, multithreaded SIMD vectorization, and query optimization. It is 10x to 50x faster than Pandas while using significantly less memory.
  - **DuckDB**: DuckDB is an in-process vectorized SQL OLAP engine (the "SQLite for Analytics"). It executes analytical SQL queries (aggregations, window functions, spatial queries) directly over local Parquet files without requiring a distributed Spark cluster.
- **How we used them:**
  - Polars performs blazing-fast local batch transformations in `src/transformers/silver_cleaner.py` and test verification.
  - DuckDB powers fast analytical aggregation and query benchmarks across local Gold Parquet files.

### 3.7 PostgreSQL 16 & Asyncpg
- **Why we used it:**
  - While Parquet/Delta excels at heavy analytical batch queries, it is ill-suited for high-concurrency, low-latency UI queries (e.g., retrieving the latest AQI for a single station in 5 milliseconds).
  - PostgreSQL 16 serves as our **Relational Serving & Metadata Tier**:
    1. Tracking stateful high-watermarks for incremental ingestion (`pipeline_watermarks`).
    2. Maintaining an active sensor registry (`monitoring_stations`).
    3. Serving curated hourly analytical marts (`gold_station_hourly_mart`) to the dashboard.
    4. Storing quarantined payload forensics (`pipeline_dead_letter_records`).
  - `asyncpg` was chosen because it communicates directly with PostgreSQL's binary frontend/backend protocol without intermediate C-extensions, executing up to 5x faster than Psycopg2 or SQLAlchemy.
- **How we used it:**
  - Deployed in Docker (`postgres:16-alpine`) on port 5432.
  - Managed via `DatabaseConnectionManager` with an asynchronous connection pool (`create_pool(min_size=2, max_size=10)`).
  - Executed idempotent bulk upserts via `ON CONFLICT (station_id, observation_hour_utc) DO UPDATE SET ...`.

### 3.8 Pydantic v2
- **Why we used it:**
  - **Runtime Contract Validation (Gate 1)**: External public APIs frequently change or emit malformed types (e.g., string `"null"` instead of null, or numbers as strings). Pydantic v2 (rewritten in Rust) performs strict type parsing and validation in microseconds.
  - **Physical Bounds Enforcement**: Prevents physically impossible sensor data (e.g., relative humidity $> 100\%$ or temperature $> 60^\circ C$) from penetrating the pipeline.
- **How we used it:**
  - Defined `BronzeEnvelope`, `OpenMeteoForecastResponse`, and `OpenAQMeasurementItem` with field validators (`@field_validator`, `ge`, `le`).

### 3.9 HTTPX & AsyncTokenBucketRateLimiter
- **Why we used it:**
  - Standard `requests` blocks Python threads. `httpx` provides non-blocking async HTTP/2 networking, timeout controls, and connection pooling.
  - **Strict \$0.00 Budget & Rate Limits**: Public APIs enforce strict rate quotas (e.g., OpenAQ community tier: 60 calls/minute; Open-Meteo: 10,000 calls/day). Exceeding these yields HTTP 429 errors and IP bans.
- **How we used it:**
  - Created `AsyncTokenBucketRateLimiter` implementing the Token Bucket algorithm with monotonic clocks (`time.monotonic()`) and `asyncio.Lock()`.
  - Integrated into `BaseAPIClient` with jittered exponential backoff (`delay = backoff_factor ** attempt + random.uniform(0.1, 0.5)`).

### 3.10 Streamlit & Plotly
- **Why we used it:**
  - Streamlit enables rapid development of reactive, state-managed Python web applications without needing a separate frontend stack (React/Vue/Node).
  - Plotly renders responsive, GPU-accelerated interactive web charts (heatmaps, line trends, spatial bubble maps, gauge meters).
- **How we used it:**
  - Designed with an executive **dark navy theme** (`src/dashboard/styles.py`).
  - Multi-page architecture (`Overview`, `Weather`, `Air Quality`, `City Comparison`, `Pipeline Health`).
  - Provider Abstraction (`BaseDashboardDataProvider`): Queries live PostgreSQL if running, and automatically falls back to `DemoDashboardDataProvider` with synthetic, realistic data if the database is offline or unseeded.

### 3.11 Databricks Community Edition & PySpark
- **Why we used it:**
  - Demonstrates enterprise Lakehouse interoperability. Databricks provides managed Apache Spark and Delta Lake engines. Databricks Community Edition provides free single-node micro-clusters at **\$0.00 cost**.
- **How we used it:**
  - Authored three production-grade PySpark notebooks in `notebooks/databricks/` implementing ACID `MERGE INTO` operations, Gate 2 data quality filters, and JDBC export into PostgreSQL.

### 3.12 Key Scientific & Mathematical Algorithms
1. **Haversine Great-Circle Distance**:
   $$\Delta\sigma = 2 \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1 \cos\phi_2 \sin^2\left(\frac{\Delta\lambda}{2}\right)} \right)$$
   $$d = R \cdot \Delta\sigma \quad (\text{where } R = 6371.0\text{ km})$$
   Used in `SpatialJoiner` to crosswalk air quality sensors to the closest weather stations within 50 km.
2. **Ideal Gas Law Unit Conversion**:
   $$\text{Concentration } (\mu g/m^3) = \frac{\text{Concentration } (ppb) \times \text{Molecular Weight } (g/mol)}{24.45}$$
   Used in `SilverDataCleaner` to standardize gases ($O_3=48.00$, $NO_2=46.01$, $SO_2=64.07$, $CO=28.01$) from $ppm/ppb$ to $\mu g/m^3$ at standard conditions ($20^\circ C, 1\text{ atm}$).
3. **US EPA Air Quality Index (AQI) Piecewise Linear Formula**:
   $$I_p = \frac{I_{hi} - I_{lo}}{BP_{hi} - BP_{lo}} \left(C_p - BP_{lo}\right) + I_{lo}$$
   Used in `AQICalculator` to convert pollutant concentrations ($PM_{2.5}, PM_{10}, O_3, NO_2, SO_2, CO$) into official sub-indices ($0-500$) and determine overall AQI via $AQI = \max(I_{p1}, I_{p2}, \dots, I_{pn})$.
4. **Deterministic SHA-256 Hashing**:
   $$\text{Observation ID} = \text{SHA256}(\text{station\_id} + \text{":"} + \text{observation\_timestamp\_utc})$$
   Guarantees strict idempotency across distributed restarts without surrogate integer auto-increments.

---

## 4. Comprehensive Codebase & File-by-File Breakdown

### 4.1 Root & Configuration Files

#### `docker-compose.yml`
- **Purpose**: Defines containerized local infrastructure: Apache Kafka 3.8.0 in KRaft mode and PostgreSQL 16 Alpine.
- **Important Code**:
  ```yaml
  services:
    kafka:
      image: apache/kafka:3.8.0
      environment:
        KAFKA_NODE_ID: 1
        KAFKA_PROCESS_ROLES: "broker,controller"
        KAFKA_CONTROLLER_QUORUM_VOTERS: "1@localhost:9093"
        KAFKA_LISTENERS: "PLAINTEXT://0.0.0.0:9092,CONTROLLER://0.0.0.0:9093"
        KAFKA_ADVERTISED_LISTENERS: "PLAINTEXT://localhost:9092"
        KAFKA_NUM_PARTITIONS: 3
    postgres:
      image: postgres:16-alpine
      ports:
        - "5432:5432"
      environment:
        POSTGRES_DB: weatherstream
        POSTGRES_USER: weatherstream_user
        POSTGRES_PASSWORD: weatherstream_password
  ```

#### `requirements.txt`
- **Purpose**: Pins all production and testing dependencies across networking, streaming, data engineering, database, and visualization.

#### `.github/workflows/ci.yml`
- **Purpose**: Automated GitHub Actions CI pipeline executing linting (`ruff`), unit/contract/integration tests (`pytest`), and enforcing a minimum **80% code coverage gate** (`--cov-fail-under=80`).

---

### 4.2 Ingestion Engine (`src/ingestion/`)

#### `src/ingestion/rate_limiter.py` (`AsyncTokenBucketRateLimiter`)
- **Purpose**: Enforces strict API rate limits using the Token Bucket algorithm with monotonic timing.
- **Important Code**:
  ```python
  class AsyncTokenBucketRateLimiter:
      def __init__(self, rate_limit: float, time_period: float = 60.0):
          self.refill_rate = rate_limit / time_period  # tokens / second
          self.capacity = float(rate_limit)
          self.tokens = self.capacity
          self.last_refill_timestamp = time.monotonic()
          self._lock = asyncio.Lock()

      async def acquire(self, tokens: int = 1) -> float:
          async with self._lock:
              while True:
                  now = time.monotonic()
                  elapsed = now - self.last_refill_timestamp
                  self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
                  self.last_refill_timestamp = now

                  if self.tokens >= tokens:
                      self.tokens -= tokens
                      return 0.0
                  sleep_duration = (tokens - self.tokens) / self.refill_rate
                  await asyncio.sleep(sleep_duration)
  ```

#### `src/ingestion/clients/base_client.py` (`BaseAPIClient`)
- **Purpose**: Base asynchronous HTTP client with connection pooling, rate limiter integration, HTTP 429 backoff, and 5xx retries.
- **Important Code**:
  ```python
  if response.status_code == 429:
      retry_after = response.headers.get("Retry-After")
      delay = float(retry_after) if retry_after and retry_after.isdigit() else (self.backoff_factor ** attempt)
      delay += random.uniform(0.1, 0.5)  # Jitter
      await asyncio.sleep(delay)
      continue
  ```

#### `src/ingestion/clients/open_meteo_client.py` (`OpenMeteoClient`)
- **Purpose**: Queries Open-Meteo current weather and hourly forecasts, wrapping them into validated `BronzeEnvelope` objects.

#### `src/ingestion/clients/openaq_client.py` (`OpenAQClient`)
- **Purpose**: Authenticates against OpenAQ API v3 using headers (`X-API-Key`), fetches sensor locations and latest air quality readings, and wraps them in `BronzeEnvelope`.

#### `src/ingestion/landing_writer.py` (`BronzeLandingWriter`)
- **Purpose**: Writes batches of `BronzeEnvelope` events to date-partitioned Parquet files on disk using PyArrow.
- **Important Code**:
  ```python
  partition_dir = self.base_dir / f"source={source_name}" / f"date={partition_date}"
  target_file = partition_dir / f"batch_{first_id}.parquet"
  pq.write_table(table, target_file, compression="snappy")
  ```

#### `src/ingestion/historical_backfill.py` (`HistoricalBackfillService`)
- **Purpose**: Coordinates backfilling historical observations in daily/weekly chunks while respecting API rate quotas.

---

### 4.3 Models (`src/models/`)

#### `src/models/envelope.py` (`BronzeEnvelope`)
- **Purpose**: Audit envelope wrapping every raw message entering Bronze storage.
- **Important Code**:
  ```python
  class BronzeEnvelope(BaseModel):
      payload_id: UUID = Field(default_factory=uuid4)
      source_name: str
      endpoint_url: str
      ingested_at_utc: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
      station_id: str
      latitude: float = Field(..., ge=-90.0, le=90.0)
      longitude: float = Field(..., ge=-180.0, le=180.0)
      raw_payload: Dict[str, Any]
  ```

#### `src/models/open_meteo_schema.py` & `src/models/openaq_schema.py`
- **Purpose**: Strict Pydantic contracts enforcing Gate 1 boundary validation and physical plausibility checks.

---

### 4.4 Streaming Tier (`src/streaming/`)

#### `src/streaming/config.py` (`KafkaConfig`)
- **Purpose**: Encapsulates broker settings, topic names, consumer groups, poll batch sizes, and timeout settings.

#### `src/streaming/producer.py` (`WeatherStreamKafkaProducer`)
- **Purpose**: Publishes `BronzeEnvelope` records to Kafka with partition key hashing and DLQ fallback.
- **Important Code**:
  ```python
  self._producer = AIOKafkaProducer(
      bootstrap_servers=self.config.bootstrap_servers,
      compression_type="gzip",
      acks="all",
      enable_idempotence=True,
  )
  record_metadata = await self._producer.send_and_wait(
      topic=target_topic,
      key=envelope.station_id.encode("utf-8"),
      value=envelope.model_dump_json().encode("utf-8"),
  )
  ```

#### `src/streaming/consumer.py` (`WeatherStreamKafkaConsumer`)
- **Purpose**: Polls Kafka partitions, parses JSON into `BronzeEnvelope`, lands to Parquet, and manually commits offsets.
- **Important Code**:
  ```python
  self._consumer = AIOKafkaConsumer(
      *self.topics,
      enable_auto_commit=False,  # Enforce manual offset commit
  )
  # Write Parquet to disk first
  written_files = self.landing_writer.write_batch(envelopes)
  # Commit offsets ONLY after files are safely synced to disk
  await self._consumer.commit()
  ```

#### `src/streaming/pipeline_runner.py`
- **Purpose**: End-to-end master pipeline coordinator ingesting data for major Indian metropolitan cities across all 7 lifecycle stages.

---

### 4.5 Transformers (`src/transformers/`)

#### `src/transformers/silver_cleaner.py` (`SilverDataCleaner`)
- **Purpose**: Enforces Gate 2 data cleansing: timestamp UTC ISO normalization, temperature outlier detection, humidity clamping, Ideal Gas Law conversions, and SHA-256 deduplication.
- **Important Code**:
  ```python
  # Ideal Gas Law Conversion to ug/m3
  ug_m3 = (ppb_value * mol_weight) / 24.45

  # Deterministic SHA-256 Observation ID
  obs_id = hashlib.sha256(f"{station_id}:{ts_utc}".encode("utf-8")).hexdigest()
  ```

#### `src/transformers/spatial_joiner.py` (`SpatialJoiner`)
- **Purpose**: Computes Haversine great-circle distances between air quality sensors and weather stations, building a spatial crosswalk within a 50 km radius.

#### `src/transformers/aqi_calculator.py` (`AQICalculator`)
- **Purpose**: Calculates US EPA pollutant sub-indices and overall AQI with regulatory health categories and advisories.

#### `src/transformers/gold_aggregator.py` (`GoldAggregator`)
- **Purpose**: Merges Silver weather and air quality records at the hourly grain, applies spatial crosswalks, computes pollutant means and overall AQI, and writes Gold Parquet files.

---

### 4.6 Database & Serving Tier (`src/database/`)

#### `src/database/schema.sql`
- **Purpose**: PostgreSQL DDL creating:
  1. `monitoring_stations`: Sensor registry and geographic coordinates.
  2. `pipeline_watermarks`: High-watermarks to guarantee zero duplicate polling.
  3. `gold_station_hourly_mart`: Analytical serving mart indexed by hour, AQI, and category.
  4. `pipeline_dead_letter_records`: Quarantine audit log for forensic inspection.

#### `src/database/connection.py` (`DatabaseConnectionManager`)
- **Purpose**: Asynchronous connection pool manager leveraging `asyncpg`.

#### `src/database/sync_service.py` (`DatabaseSyncService`)
- **Purpose**: Bulk-upserts Gold Mart records into PostgreSQL (`ON CONFLICT (station_id, observation_hour_utc) DO UPDATE SET ...`).

#### `src/database/queries.py` (`DatabaseQueryService`)
- **Purpose**: Optimized analytical queries for the dashboard, including `get_top_worst_aqi_stations` and `get_wind_particulate_correlation_data`.

---

### 4.7 Dashboard Tier (`src/dashboard/`)

#### `src/dashboard/app.py`
- **Purpose**: Streamlit UI entry point. Initializes layout, applies custom dark navy CSS, checks data provider availability, and routes to individual pages.

#### `src/dashboard/data/` (`BaseDashboardDataProvider`, `LiveDashboardDataProvider`, `DemoDashboardDataProvider`, `CachedDashboardDataProvider`)
- **Purpose**: Provider abstraction layer. `LiveDashboardDataProvider` executes async queries against PostgreSQL. If the database is unavailable, `DemoDashboardDataProvider` generates realistic synthetic telemetry. `CachedDashboardDataProvider` caches data via `st.cache_data`.

#### `src/dashboard/pages/`
- **`overview.py`**: City overview, executive KPI cards, air quality gauge, current weather, and 24-hour pollutant trends.
- **`weather.py`**: Temperature, humidity, surface pressure, wind vector analysis, and correlation scatter plots.
- **`air_quality.py`**: Detailed breakdown across $PM_{2.5}, PM_{10}, O_3, NO_2, SO_2, CO$, health advisories, and dispersion analysis.
- **`comparison.py`**: Multi-city side-by-side benchmarking and correlation heatmaps.
- **`health.py`**: Ingestion pipeline status, Kafka partition lag, Bronze/Silver/Gold file counters, and DLQ audit log.

---

### 4.8 Databricks PySpark Lakehouse (`notebooks/databricks/`)

#### `01_bronze_to_silver_lakehouse.py`
- **Purpose**: Reads Bronze Parquet from DBFS/S3, unpacks raw JSON columns, applies Gate 2 quality rules, and performs idempotent `MERGE INTO` into Silver Delta tables.

#### `02_silver_to_gold_marts.py`
- **Purpose**: Spatio-temporal joins between weather and air quality Delta tables using PySpark SQL, computing hourly averages and EPA AQI.

#### `03_gold_to_postgresql_serving.py`
- **Purpose**: High-throughput JDBC export from Gold Delta Lake into PostgreSQL serving tables.

---

## 5. The Ultimate Data Engineering Interview Preparation Guide

When interviewing for Data Engineering, Big Data, or Analytics Engineering roles, use this section as your definitive script and conceptual framework.

### Question 1: "Can you tell me about the WeatherStream project and your specific role?"
> **Your Answer:**
> "WeatherStream is an end-to-end Data Engineering Lakehouse platform I architected to ingest, stream, harmonize, and serve high-velocity weather and atmospheric air quality telemetry across major metropolitan hubs.
>
> In this project, I owned the entire engineering lifecycle:
> 1. I built asynchronous ingestion microservices in Python with token-bucket rate limiting and exponential backoff to interface with Open-Meteo and OpenAQ v3 APIs.
> 2. I designed an event streaming architecture using Apache Kafka in KRaft mode, creating station-keyed partitioned topics to guarantee strict temporal ordering per sensor.
> 3. I implemented an enterprise Medallion Architecture: landing raw immutable events in partitioned Bronze Parquet files, cleansing and converting pollutant concentrations via the Ideal Gas Law into Silver Delta tables, and performing Haversine-based spatio-temporal joins to generate Gold analytical marts with US EPA Air Quality Index models.
> 4. For serving, I built an asynchronous PostgreSQL relational layer with `asyncpg` for sub-second dashboard endpoints and developed a multi-page operational visual intelligence platform using Streamlit and Plotly.
> 5. Throughout the system, I enforced strict data contracts with Pydantic v2, achieved 86% automated test coverage in CI/CD, and maintained a strict \$0.00 infrastructure cost footprint."

---

### Question 2: "Why did you use JSON between the external API and Kafka, but switched to Parquet and Delta Lake in the storage layers?"
> **Your Answer:**
> "That was a deliberate architectural choice based on the requirements of each pipeline stage:
>
> **From API to Kafka (JSON)**:
> External sensor APIs frequently exhibit schema drift—new pollutant fields appear, sensor nesting structures shift, or optional metadata is added. If we imposed a rigid binary schema at the edge, any upstream change would cause Kafka producers to fail. Wrapping the raw API response in a lightweight, JSON-serialized `BronzeEnvelope` decouples ingestion from schema evolution and ensures 100% ingestion reliability.
>
> **In Bronze, Silver, and Gold (Parquet & Delta Lake)**:
> Storing terabytes of JSON on disk is highly inefficient because JSON is row-oriented text with massive key duplication. Parquet provides columnar storage with dictionary encoding and Snappy compression, cutting disk footprint by 75-90% and dramatically accelerating analytical queries via column projection and dictionary pruning.
>
> In Silver and Gold, we introduced Delta Lake on top of Parquet to obtain ACID transactional guarantees, schema enforcement, and the ability to execute idempotent `MERGE INTO` operations, which are essential for deduplication and backfilling."

---

### Question 3: "Why did you choose Apache Kafka in KRaft mode instead of ZooKeeper, and why did you partition by station_id?"
> **Your Answer:**
> "First, **KRaft mode (Kafka Raft)** eliminates the external ZooKeeper dependency entirely. ZooKeeper introduced operational overhead, dual-cluster synchronization issues, and high memory footprints. KRaft manages consensus directly within the Kafka broker, drastically reducing operational complexity and resource consumption, making it ideal for both high-throughput production clusters and efficient local environments.
>
> Second, **partitioning by `station_id`** is critical for time-series integrity. In Kafka, ordering is guaranteed *only within a single partition*, not across the entire topic. By hashing the `station_id` as the message key, all historical and incremental readings for a specific weather or air monitoring station are routed to the exact same partition. This prevents race conditions where an older sensor update could overwrite a newer one downstream."

---

### Question 4: "How did you ensure reliable processing between Kafka and your Bronze storage? Can you explain your delivery semantics?"
> **Your Answer:**
> "We achieved an **At-Least-Once Delivery Guarantee with End-to-End Idempotency**:
>
> 1. **On the Producer Side**: We enabled `enable_idempotence=True` and `acks="all"`. The Kafka broker assigns internal sequence numbers to every message batch, guaranteeing that network retries never produce duplicate entries on the broker.
> 2. **On the Consumer Side**: We explicitly disabled auto-committing offsets (`enable_auto_commit=False`). When the consumer polls a batch from Kafka, it first deserializes the payload, validates the envelope, and persists the batch to disk as a date-partitioned Snappy-compressed Parquet file. Only after the operating system confirms the file write does the consumer manually commit the Kafka offset. If the consumer crashes midway, no data is lost; upon restart, it re-reads the uncommitted batch.
> 3. **Downstream Idempotency**: In the Silver layer and PostgreSQL serving tables, every record has a deterministic SHA-256 primary key derived from `station_id` and `timestamp`. Any duplicate records re-read from Kafka are silently deduplicated using SQL `ON CONFLICT DO UPDATE` or Delta `MERGE INTO`."

---

### Question 5: "How did you handle the spatial discrepancy between weather stations and air quality sensors?"
> **Your Answer:**
> "Air quality sensors are deployed in localized urban areas, while weather observation stations are often located at airports or on regional meteorological grids.
>
> To bridge this gap, I designed the `SpatialJoiner` service. It extracts the geographic coordinates (latitude and longitude) of all active air quality sensors and weather grid points, and applies the **Haversine Great-Circle Distance formula** to compute pairwise spherical surface distances:
>
> $$d = 2R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1 \cos\phi_2 \sin^2\left(\frac{\Delta\lambda}{2}\right)} \right)$$
>
> It builds an in-memory spatial crosswalk mapping each air quality sensor to its nearest meteorological station within a configurable threshold of 50 km. During Gold mart generation, the hourly air quality readings are joined against the matched weather station's observations, allowing us to perform multi-variate correlations like wind dispersion versus $PM_{2.5}$ concentration."

---

### Question 6: "What data quality issues did you encounter with raw environmental data, and how did you resolve them?"
> **Your Answer:**
> "Raw atmospheric telemetry has several notable data quality challenges:
>
> 1. **Unit Inconsistencies**: OpenAQ sensors report gas concentrations in disparate units—some in parts per billion ($ppb$), some in parts per million ($ppm$), and others in micrograms per cubic meter ($\mu g/m^3$). In `SilverDataCleaner`, I implemented unit standardization based on the **Ideal Gas Law**:
>    $$\mu g/m^3 = \frac{ppb \times \text{Molecular Weight}}{24.45}$$
>    using standard pollutant molar masses ($O_3=48.00$, $NO_2=46.01$, $SO_2=64.07$, $CO=28.01$) at $20^\circ C$ and $1\text{ atm}$.
> 2. **Physical Sensor Malfunctions**: Low-cost optical sensors occasionally report negative values (due to baseline calibration drift) or extreme spikes (e.g., relative humidity $> 100\%$ or $PM_{2.5} > 1000\,\mu g/m^3$). I built a two-gate validation system:
>    - **Gate 1 (Pydantic)**: Checks schema typing and rejects structurally invalid payloads to the Dead Letter Queue.
>    - **Gate 2 (Silver Cleaner)**: Clamps humidity to $[0, 100\%]$, converts wind speed from $km/h$ to $m/s$, and flags physical outliers with audit metadata (`FLAGGED_OUTLIER_TEMP`)."

---

### Question 7: "How is the US EPA Air Quality Index calculated in your pipeline?"
> **Your Answer:**
> "The US EPA AQI is not a simple linear average; it is a piecewise linear function mapped across defined pollutant concentration breakpoints for $PM_{2.5}, PM_{10}, O_3, NO_2, SO_2,$ and $CO$.
>
> For each pollutant concentration $C_p$, the sub-index $I_p$ is calculated using:
> $$I_p = \frac{I_{hi} - I_{lo}}{BP_{hi} - BP_{lo}} \left(C_p - BP_{lo}\right) + I_{lo}$$
> where $[BP_{lo}, BP_{hi}]$ represents the concentration breakpoint interval and $[I_{lo}, I_{hi}]$ represents the index category interval (e.g., 51 to 100 for Moderate).
>
> Once sub-indices are calculated for all available pollutants at a station during an hour, the **overall AQI is governed by the maximum sub-index**:
> $$AQI = \max(I_{PM2.5}, I_{PM10}, I_{O3}, I_{NO2}, I_{SO2}, I_{CO})$$
> The pollutant yielding this maximum index is designated as the **dominant pollutant**, and the system automatically assigns the official EPA health advisory category (Good, Moderate, Unhealthy for Sensitive Groups, Unhealthy, Very Unhealthy, or Hazardous)."

---

### Question 8: "Why do you have both DuckDB/Delta Lake and PostgreSQL in your architecture? Isn't that redundant?"
> **Your Answer:**
> "No, they serve fundamentally different access patterns in a production data architecture:
>
> - **DuckDB & Delta Lake (Analytical OLAP Tier)**:
>   Designed for large-scale, column-oriented scans, complex aggregations, window functions, and historical data lake processing across Parquet files. They excel at batch transformations and training machine learning models across millions of historical records, but they are not optimized for sub-millisecond point lookups or concurrent transactional updates.
> - **PostgreSQL 16 (Operational Serving & Metadata Tier)**:
>   Designed for high-concurrency, low-latency relational access (OLTP). It tracks ingestion state (`pipeline_watermarks`), stores quarantined payload forensics, and serves the Streamlit dashboard with indexed point queries (e.g., 'fetch latest metrics for Anand Vihar') in under 5 milliseconds.
>
> Combining an OLAP lakehouse with a relational serving tier represents the industry-standard **Serving Layer Pattern** in modern data architectures."

---

### Question 9: "How did you manage API rate limits and ensure the project adhered to a \$0.00 cost budget?"
> **Your Answer:**
> "We implemented multi-layered cost and throttling controls:
>
> 1. **Token Bucket Rate Limiting**: I engineered `AsyncTokenBucketRateLimiter` with an asynchronous lock and monotonic clock, ensuring requests never exceed API provider quotas (e.g., OpenAQ's 60 calls/minute).
> 2. **HTTP 429 & Jittered Backoff**: If an external API signals a rate limit, the client parses the `Retry-After` header and applies exponential backoff with randomized jitter to prevent the 'thundering herd' problem.
> 3. **High-Watermark Checkpointing**: In PostgreSQL, `pipeline_watermarks` stores the latest timestamp fetched per station. Incremental ingestion workers query only records strictly newer than this watermark, eliminating redundant polling and saving bandwidth.
> 4. **Zero-Cost Infrastructure**: We used Dockerized open-source Kafka and PostgreSQL locally, free-tier external APIs, and Databricks Community Edition for Spark/Delta jobs, keeping infrastructure expenditure at exactly \$0.00."

---

### Question 10: "If the pipeline were scaled to 100,000 sensors globally, what bottlenecks would you expect and how would you evolve the architecture?"
> **Your Answer:**
> "Scaling to 100,000 sensors would introduce three main bottlenecks, which I would resolve as follows:
>
> 1. **Ingestion & Network Bottlenecks**:
>    A single Python runner cannot poll 100,000 REST endpoints. I would migrate the polling workers to a distributed task queue (such as Celery with Redis or Apache Airflow / Temporal) orchestrated on Kubernetes (EKS/GKE), or transition from REST polling to a webhook/MQTT ingestion model where sensors push directly to an API gateway.
> 2. **Kafka Partitioning & Cluster Sizing**:
>    We would expand the Kafka cluster to multiple brokers with 32+ partitions per topic, distribute consumer groups across dedicated worker nodes, and implement Avro serialization with Confluent Schema Registry to reduce payload serialization overhead compared to JSON.
> 3. **Lakehouse Compaction & Serving**:
>    Writing thousands of small Parquet files creates the 'small files problem'. We would introduce Spark Structured Streaming with Delta Lake micro-batching (e.g., 1-minute triggers) and enable Delta `OPTIMIZE` and `Z-ORDER BY (station_id, observation_hour_utc)`. For the serving layer, we would replace single-node PostgreSQL with a distributed analytical database like ClickHouse or Snowflake."

---

## 6. Project Checklist & Verification Summary

| Stage / Component | Implementation Status | Test & Verification Metric |
|---|---|---|
| **API Clients & Networking** | `httpx`, `AsyncTokenBucketRateLimiter` | Verified against Open-Meteo & OpenAQ v3 |
| **Contract Validation** | Pydantic v2 Models (`BronzeEnvelope`) | Gate 1 boundary validation |
| **Message Broker** | Apache Kafka 3.8.0 KRaft (Port 9092) | 3 topics, station-key partitioning |
| **Streaming Producer/Consumer** | `aiokafka` async pipeline | Idempotent producer, manual offset commit |
| **Bronze Storage** | Partitioned Snappy Parquet | Partitioned by `source=*` and `date=*` |
| **Silver Transformations** | `SilverDataCleaner` | Ideal Gas Law conversion, SHA-256 deduplication |
| **Spatial Matching** | `SpatialJoiner` (Haversine formula) | 50 km Great-Circle linkage crosswalk |
| **AQI Modeling** | `AQICalculator` (US EPA formula) | Multi-pollutant sub-index & max AQI calculation |
| **Gold Marts** | `GoldAggregator` (Hourly Marts) | Partitioned hourly analytical Parquet |
| **Relational Serving** | PostgreSQL 16 Alpine (`asyncpg`) | 4 relational tables, watermarks, indexes |
| **Visual Dashboard** | Streamlit + Plotly | 5 pages, dark navy design, live/demo providers |
| **Databricks Lakehouse** | 3 PySpark Delta Lake Notebooks | ACID `MERGE INTO`, Gate 2 quality filters |
| **Automated Testing** | `pytest`, `respx`, `pytest-cov` | **48 passed, 86% code coverage** |
| **CI/CD Quality Gate** | GitHub Actions (`ci.yml`) | Automated Ruff linting, test coverage failure gate |
| **Cost Budget** | 100% Free Tiers & Local Containers | Exactly **\$0.00 Cloud Cost** |

---
*Documented and certified under Project Titan V2 Master Directives for Chanakya Sree Harsha G.*
