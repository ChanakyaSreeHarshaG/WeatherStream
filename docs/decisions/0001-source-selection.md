# ADR 0001: Selection of Primary Weather and Air Quality Data Sources

- **Status**: Proposed (Pending User Confirmation)
- **Date**: 2026-11-30
- **Author**: Solution Architect (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
The WeatherStream platform requires reliable, global, and multi-parameter weather observations and ambient air quality data streams to power its Medallion Lakehouse pipeline. To satisfy the project's foundational constraints:
- Services must operate at **\$0.00 cost** and not require credit cards or billing accounts.
- APIs must offer historical backfill archives as well as sub-hourly incremental sensor readings.
- The sources must provide comprehensive parameters (temperature, humidity, pressure, wind, solar radiation, $PM_{2.5}$, $PM_{10}$, $O_3$, $NO_2$, $SO_2$, $CO$).

---

## 2. Decision
We select **Open-Meteo** as the primary weather observation and forecast data provider, and **OpenAQ API v3** as the primary global air quality monitoring data provider.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We chose **Open-Meteo** for meteorological variables and **OpenAQ API v3** for air quality pollutant telemetry as the primary upstream data sources for WeatherStream.

### Question 2: Why was it necessary?
A streaming data platform cannot function without clearly defined upstream data contracts, rate limits, schema definitions, and ingestion protocols. Selecting these sources defines our API client architectures, Pydantic schemas, and Bronze landing structures.

### Question 3: What alternatives were considered?
1. **OpenWeatherMap API**:
   - *Pros*: Widely recognized, rich dataset.
   - *Cons*: Historical data requires paid tiers ("One Call by Call" requires credit card registration). Strict paywalls violate the zero-cost requirement.
2. **WeatherAPI.com**:
   - *Pros*: Easy REST endpoints.
   - *Cons*: Free tier limits history to 7 days; requires ongoing key renewal; lower rate limits.
3. **National Weather Service (NOAA NWS API)**:
   - *Pros*: Public domain, completely free, no API key needed.
   - *Cons*: Limited to United States territory; global station backfill not available. Kept as a secondary backup.
4. **AirNow (EPA)**:
   - *Pros*: Authoritative US air quality.
   - *Cons*: Limited geographic footprint outside the US; slower registration approval process.

### Question 4: Why was this approach selected?
- **Open-Meteo**: 100% free for non-commercial use, requires **zero API keys** and **no credit card**, provides an unbroken historical archive dating back to 1940, and supports both forecast and historical endpoints with up to 10,000 requests/day.
- **OpenAQ v3**: Global open-data standard aggregating governmental sensors across 150+ countries. Its v3 API is modern, RESTful, provides free community access, and explicitly standardizes particulate matter and gas measurements without requiring credit card registration.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Exactly \$0.00 financial cost.
  - No risk of surprise cloud billing.
  - Zero barriers to local developer setup (Open-Meteo requires no secret keys at all).
  - High data granularity (hourly, 15-minute, and daily).
- **Disadvantages**:
  - OpenAQ v3 free community tier has a 60 requests/minute rate limit, requiring deliberate client-side throttling.
  - OpenAQ requires free user registration at `api.openaq.org` to generate an API key.

### Question 6: What files, modules, schemas, or workflows are affected?
- `src/ingestion/clients/open_meteo.py`: Dedicated async HTTP client.
- `src/ingestion/clients/openaq.py`: Dedicated async HTTP client with rate-limiting token bucket.
- `src/models/open_meteo_schema.py`: Pydantic V2 raw response models.
- `src/models/openaq_schema.py`: Pydantic V2 raw response models.
- `docs/data-sources.md`: Official registry and documentation.
- `docs/data-dictionary.md`: Schema definitions across Bronze, Silver, Gold.
- `.env.example`: Environmental variable definitions.

### Question 7: How does the implementation reflect this decision?
- The ingestion engine implements distinct workers (`OpenMeteoClient` and `OpenAQClient`) using `httpx` with asynchronous connection pooling.
- Both clients inject standard audit metadata (`payload_id`, `source_name`, `ingested_at_utc`) into the Bronze envelope.
- Rate-limiting middleware ensures compliance with the 60 requests/minute limit for OpenAQ and 600/minute limit for Open-Meteo.

### Question 8: What future limitations or consequences should we understand?
- If the project requires real-time coverage of tens of thousands of simultaneous sensors, multiple OpenAQ query batches or local historical caching will be required to remain within rate limits.
- If Open-Meteo or OpenAQ alter their schema versions, contract validation in `tests/contract/` will flag the drift before raw payloads corrupt the Silver layer.
