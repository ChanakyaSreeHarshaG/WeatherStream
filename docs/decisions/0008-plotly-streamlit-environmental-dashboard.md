# ADR 0008: Plotly and Streamlit Multi-Page Environmental Intelligence Dashboard

## Status
Accepted

## Context
WeatherStream requires a high-performance, responsive operational monitoring dashboard providing real-time environmental intelligence across Indian metropolitan regions and state monitoring networks. The dashboard must serve as the primary operational UI, presenting:
1. High-level KPIs (temperature, humidity, PM2.5, data completeness) with rolling deltas.
2. Spatio-temporal trends across meteorological physics and ambient criteria pollutants.
3. An interactive geospatial snapshot of India color-coded by US EPA and Indian AQI standards.
4. Five distinct functional perspectives:
   - *Environmental Overview* (matches visual design reference: dark navy aesthetic, elevated cards, radial pollutant gauges, rainfall/weather dual-axis, pipeline status).
   - *Weather Analytics* (meteorological distributions, diurnal cycles, temperature-humidity correlations).
   - *Air Quality Analytics* (criteria pollutants PM2.5, PM10, NO2, SO2, CO, O3, EPA limit thresholds).
   - *City Comparison* (cross-regional leaderboards, cleanest vs. most polluted rankings, sortable tables, and one-click CSV export).
   - *Pipeline Health* (Medallion Lakehouse layer status: Bronze raw landing, Silver Gate 1 & 2 physics validations, Gold Mart watermarks, DLQ audit, and PostgreSQL connection pool health).
5. Dual-mode execution supporting live PostgreSQL 16 serving tier queries and a realistic offline demo engine explicitly labeled `DEMO DATA`.

## Decision
We engineered a modular dashboard architecture in `src/dashboard/` utilizing **Python, Streamlit, and Plotly**:
- **Design System & Theme**: Custom CSS injected dark navy space cadet aesthetic (`#0b111e` canvas, `#131c31` elevated cards, `#1e293b` borders, and vibrant domain color tokens for temperature, humidity, PM2.5, and AQI bands).
- **Data Provider Abstraction (`src/dashboard/data/`)**: An abstract base provider (`BaseDashboardDataProvider`) with two concrete implementations:
  - `LiveDashboardDataProvider`: Queries the live PostgreSQL serving tier and Gold Lakehouse marts with automatic fallback resilience.
  - `DemoDashboardDataProvider`: Deterministic, synthetic demonstration engine providing offline evaluation capability, prominently tagged with yellow/orange `⚠️ DEMO DATA` status pills.
- **Reusable Component Library (`src/dashboard/components/`)**:
  - `sidebar.py`: Branding header, page routing buttons, settings drawer (with demo mode toggle), about modal, and footer promo badge.
  - `top_bar.py`: Select City, Time Range, View (Daily/Hourly/Weekly), and live timestamp status pill.
  - `kpi_cards.py`: 4 circular icon metric cards with deltas.
  - `charts.py`: Plotly chart builders with shared dark navy layouts (`PLOTLY_DARK_LAYOUT`).
  - `pipeline_widget.py`: Medallion stage checklist with green checkmarks and throughput sparklines.
  - `footer.py`: Standardized source attribution (Open-Meteo & OpenAQ v3), units, and repository links.
- **Five Specialized Pages (`src/dashboard/pages/`)**:
  - `overview.py`: Complete faithful recreation of the reference dashboard image.
  - `weather.py`: In-depth atmospheric physics analytics.
  - `air_quality.py`: Criteria pollutant distributions and particulate ratios.
  - `comparison.py`: Inter-city benchmarking, rankings, and CSV export.
  - `health.py`: End-to-end lakehouse observability and DLQ inspection.

## Alternatives Considered
1. **Monolithic Single-File Dashboard**:
   - *Rejected*: Inflexible, difficult to test, and violates single-responsibility principle.
2. **External BI Tools (Grafana / Superset)**:
   - *Rejected*: Requires additional heavy daemon containers, configuration overhead, and violates the zero-cost lightweight developer experience constraint.
3. **Pure Streamlit Native Charts (`st.line_chart`, `st.bar_chart`)**:
   - *Rejected*: Altair/Vega-lite default wrappers in Streamlit lack the rich gradient fills, custom dual-axis capabilities, radial gauges, and fine-grained dark navy styling required to faithfully match the reference design.

## Consequences
### Positive
- Strict visual parity with the provided reference design.
- Complete modularity: individual pages, components, and data providers can be unit-tested in isolation.
- Offline resilience: developers and reviewers can run the full UI without requiring local Kafka or PostgreSQL running.
- Zero-cost budget adherence ($0.00): all libraries (`streamlit`, `plotly`) are open-source.

### Negative
- Plotly adds a lightweight dependency (`plotly>=5.20.0`) to the virtual environment (~9.7 MB).

## Implementation Details
- Core modules created:
  - `src/dashboard/config.py`
  - `src/dashboard/styles.py`
  - `src/dashboard/data/base_provider.py`
  - `src/dashboard/data/demo_provider.py`
  - `src/dashboard/data/live_provider.py`
  - `src/dashboard/components/sidebar.py`
  - `src/dashboard/components/top_bar.py`
  - `src/dashboard/components/kpi_cards.py`
  - `src/dashboard/components/charts.py`
  - `src/dashboard/components/pipeline_widget.py`
  - `src/dashboard/components/footer.py`
  - `src/dashboard/pages/overview.py`
  - `src/dashboard/pages/weather.py`
  - `src/dashboard/pages/air_quality.py`
  - `src/dashboard/pages/comparison.py`
  - `src/dashboard/pages/health.py`
  - `src/dashboard/app.py`
- Verification: 57 automated tests passing with 100% success rate.
