# Testing Strategy & Quality Assurance Protocol

This document defines the testing methodology, automated test suites, execution commands, and verification criteria for WeatherStream.

---

## 1. Testing Pyramid & Principles

To maintain strict cost control and complete offline reliability, **no automated test should ever make live requests to external paid or quota-limited APIs during continuous integration**.

```mermaid
flowchart TD
    E2E["End-to-End Pipeline Tests (10%)<br/>(Synthetic stream through local Bronze-Silver-Gold)"]
    INT["Integration & Contract Tests (30%)<br/>(Pydantic contracts, mock Kafka & SQLite/Postgres)"]
    UNIT["Unit Tests (60%)<br/>(Data cleaning, physics checks, unit conversions, AQI calculations)"]
    
    UNIT --> INT --> E2E
```

---

## 2. Test Suites Overview

| Suite | Focus | Tools | Execution Target |
|---|---|---|---|
| **Unit Tests** | Physical plausibility bounds, metric conversions, AQI calculations, hash generation | `pytest`, `pytest-cov` | `tests/unit/` |
| **API Contract Tests** | Verifying mocked API responses against Pydantic schema models | `pytest`, `respx`, `httpx` | `tests/contract/` |
| **Pipeline Integration Tests** | End-to-end transformation from raw Bronze envelope to Silver/Gold | `pytest`, `polars`, `duckdb` | `tests/integration/` |
| **Data Quality Tests** | Schema drift detection, nullability, boundary enforcement | `pydantic`, custom quality suite | `tests/data_quality/` |

---

## 3. Test Execution Commands

### 3.1 Run All Unit Tests
```powershell
pytest tests/unit -v
```

### 3.2 Run Unit Tests with Coverage Report
```powershell
pytest tests/unit --cov=src --cov-report=term-missing --cov-report=html
```

### 3.3 Run Contract Verification Tests
```powershell
pytest tests/contract -v
```

### 3.4 Run Full Automated Test Suite
```powershell
pytest -v --durations=10
```

---

## 4. Contract Testing & Mocking Standards

External APIs must be tested against realistic recorded fixtures without issuing real outbound HTTP traffic:
- Open-Meteo responses: Mocked using sample JSON payloads stored in `tests/fixtures/open_meteo/`.
- OpenAQ responses: Mocked using sample JSON payloads stored in `tests/fixtures/openaq/`.
- Library: Use `respx` for mocking `httpx` calls.

Example test fixture pattern:
```python
import respx
import httpx
import pytest
from src.ingestion.clients.open_meteo import OpenMeteoClient

@respx.mock
def test_open_meteo_client_parses_temperature():
    mock_url = "https://api.open-meteo.com/v1/forecast"
    respx.get(mock_url).mock(
        return_value=httpx.Response(200, json={
            "latitude": 52.52,
            "longitude": 13.41,
            "current": {"temperature_2m": 15.2, "relative_humidity_2m": 65}
        })
    )
    client = OpenMeteoClient()
    result = client.fetch_current_weather(lat=52.52, lon=13.41)
    assert result.temperature_celsius == 15.2
    assert result.relative_humidity_pct == 65
```

---

## 5. Quality Gate for Pull Requests & Releases
Before committing or submitting pull requests:
- 100% test pass rate across all suites.
- Minimum 85% test coverage on `src/models/`, `src/transformers/`, and `src/utils/`.
- Zero unhandled exceptions or secret leakage.
