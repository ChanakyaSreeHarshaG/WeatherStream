# ADR 0005: Spatio-Temporal Join Architecture & Regulatory Air Quality Index (AQI) Modeling in the Gold Layer

- **Status**: Accepted
- **Date**: 2026-11-30
- **Author**: Solution Architect & Lakehouse Specialist (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
Silver layer tables store cleansed observations separately for meteorology (`weather_observations`) and ambient pollution (`air_quality_measurements`). However, air pollutants are strongly governed by meteorological physics (wind dispersion, temperature inversions, precipitation washout). 

Moreover, physical air quality stations are located at exact street-level coordinates, whereas weather models forecast on grid nodes. To extract actionable health intelligence and support predictive modeling, the platform must link each sensor to its nearest meteorological observation point, compute regulatory US EPA Air Quality Index (AQI) metrics, and publish an aggregated Gold analytical mart.

---

## 2. Decision
We implement a **Gold Layer Spatio-Temporal Mart Generator** featuring:
1. **Haversine Great-Circle Spatial Nearest-Neighbor Matching**: Mathematically links each air quality station to its closest weather station within a 50 km radius.
2. **Piecewise Linear US EPA Air Quality Index (AQI) Calculation**: Evaluates sub-indices for $PM_{2.5}, PM_{10}, O_3, NO_2, SO_2, CO$, determines the overall AQI, dominant pollutant, and health advisory tier.
3. **Dual Execution Engine**:
   - Local analytical aggregator (`src/transformers/gold_aggregator.py`) writing date-partitioned Parquet tables.
   - Enterprise PySpark notebook (`notebooks/databricks/02_silver_to_gold_marts.py`) using window functions and Delta Lake `MERGE INTO`.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We established the Gold Layer analytical schema, joining disparate spatial points using Haversine distance and computing regulatory composite AQI values with hourly aggregation.

### Question 2: Why was it necessary?
Without spatial joins and index calculations, raw concentration numbers ($\mu g/m^3$) provide limited intuitive meaning to citizens, public health officials, or downstream machine learning models.

### Question 3: What alternatives were considered?
1. *Exact Coordinate Matching*: Requiring exact coordinate parity ($lat_{aq} == lat_w$). Discarded because physical air stations never coincide exactly with weather grid points.
2. *Cartesian Euclidean Distance*: $d = \sqrt{\Delta x^2 + \Delta y^2}$. Discarded because flat Euclidean distance distorts distances at higher latitudes due to Earth's curvature.
3. *Third-Party Commercial Geocoding APIs*: Discarded to maintain the strict **$0.00 zero-cost budget** without external network dependencies.

### Question 4: Why was this approach selected?
The Haversine formula runs locally with zero external network overhead, is computationally lightweight ($O(N \times M)$ stations), and provides $<0.5\%$ error across terrestrial coordinates. The EPA AQI calculation adheres to global regulatory standards.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Accurate spatial pairing across arbitrary geographic coordinates.
  - Generates single unified analytical tables ready for BI visualization and ML training.
  - Zero financial cost ($0.00).
- **Disadvantages**:
  - If a weather station is $>50\text{ km}$ away in rural regions, meteorological fields remain null unless the search radius is expanded.

### Question 6: What files, modules, schemas, or workflows are affected?
- `src/transformers/spatial_joiner.py`
- `src/transformers/aqi_calculator.py`
- `src/transformers/gold_aggregator.py`
- `notebooks/databricks/02_silver_to_gold_marts.py`
- `docs/data-dictionary.md` (`gold_hourly_weather_air_quality_mart`)

### Question 7: How does the implementation reflect this decision?
- `SpatialJoiner` produces a spatial crosswalk dictionary with distance in km.
- `AQICalculator` applies EPA linear interpolation across concentration breakpoints.
- `GoldAggregator` merges hourly time buckets and exports date-partitioned Parquet files ready for PostgreSQL loading.

### Question 8: What future limitations or consequences should we understand?
- If expanding to hundreds of thousands of stations, a KD-Tree, BallTree, or Uber H3 hexagonal spatial indexing system can replace the brute-force spatial crosswalk to maintain sub-second performance.
