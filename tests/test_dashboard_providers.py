"""Unit tests for WeatherStream Dashboard Data Providers."""

import pandas as pd
import pytest

from src.dashboard.data.demo_provider import DemoDashboardDataProvider
from src.dashboard.data.live_provider import LiveDashboardDataProvider


def test_demo_provider_contracts():
    """Verify DemoDashboardDataProvider satisfies all interface contracts."""
    provider = DemoDashboardDataProvider()

    # 1. Demo Mode Flag
    assert provider.is_demo_mode() is True

    # 2. Cities
    cities = provider.get_cities()
    assert len(cities) >= 5
    assert any(c["name"] == "Delhi" for c in cities)

    # 3. KPIs
    kpis = provider.get_kpis()
    assert kpis["avg_temp_c"] == 28.4
    assert kpis["avg_humidity_pct"] == 67.0
    assert kpis["avg_pm25"] == 34.8
    assert kpis["data_completeness_pct"] == 96.8

    # 4. Temperature Trend
    temp_df = provider.get_temperature_trend()
    assert isinstance(temp_df, pd.DataFrame)
    assert not temp_df.empty
    assert "date" in temp_df.columns
    assert "temperature" in temp_df.columns
    assert "rolling_7d" in temp_df.columns

    # 5. Air Quality Trend
    aq_df = provider.get_air_quality_trend()
    assert isinstance(aq_df, pd.DataFrame)
    assert not aq_df.empty
    assert "pm25" in aq_df.columns
    assert "rolling_7d" in aq_df.columns

    # 6. City Comparison
    comp_df = provider.get_city_comparison("Temperature")
    assert isinstance(comp_df, pd.DataFrame)
    assert "city" in comp_df.columns
    assert "value" in comp_df.columns
    assert "unit" in comp_df.columns

    # 7. Pollutant Breakdown
    breakdown = provider.get_pollutant_breakdown()
    assert breakdown["pm25"] == 34.8
    assert breakdown["no2"] == 68.2
    assert breakdown["pm10"] == 18.4
    assert breakdown["aqi"] == 78

    # 8. Rainfall Weather
    rain_df = provider.get_rainfall_weather()
    assert isinstance(rain_df, pd.DataFrame)
    assert "rainfall_mm" in rain_df.columns
    assert "humidity_pct" in rain_df.columns

    # 9. Map Snapshot
    map_data = provider.get_map_snapshot()
    assert len(map_data) >= 5
    assert all("lat" in m and "lon" in m and "aqi" in m for m in map_data)

    # 10. Pipeline Health
    health = provider.get_pipeline_health()
    assert health["status"] == "All Systems Operational"
    assert len(health["stages"]) == 3
    assert len(health["throughput"]) > 0

    # 11. Key Insights
    insights = provider.get_key_insights()
    assert len(insights) >= 3

    # 12. Detailed Table
    detail_df = provider.get_detailed_table()
    assert isinstance(detail_df, pd.DataFrame)
    assert not detail_df.empty
    assert "Observation Time" in detail_df.columns
    assert "City" in detail_df.columns
    assert "PM2.5 (µg/m³)" in detail_df.columns


def test_live_provider_city_extraction():
    """Verify LiveDashboardDataProvider correctly extracts clean city names."""
    provider = LiveDashboardDataProvider()
    assert provider.is_demo_mode() is False

    assert provider._extract_clean_city("Anand Vihar, New Delhi - DPCC", "STATION-DELHI") == "Delhi"
    assert provider._extract_clean_city("Colaba, Mumbai - MPCB", "STATION-MUMBAI") == "Mumbai"
    assert provider._extract_clean_city("Sanegurava Halli, Bengaluru - KSPCB", "STATION-BENGALURU") == "Bengaluru"
    assert provider._extract_clean_city("Sanathnagar, Hyderabad - TSPCB", "STATION-HYDERABAD") == "Hyderabad"
    assert provider._extract_clean_city("Jadavpur, Kolkata - WBPCB", "STATION-KOLKATA") == "Kolkata"
    assert provider._extract_clean_city("Velachery Res. Area, Chennai - CPCB", "STATION-CHENNAI") == "Chennai"
"""Additional unit tests for LiveDashboardDataProvider methods and fallbacks."""

import pytest
import pandas as pd
from unittest.mock import AsyncMock, patch, MagicMock

from src.dashboard.data.live_provider import LiveDashboardDataProvider


def test_live_provider_methods_with_mocked_db():
    """Verify LiveDashboardDataProvider gracefully handles methods."""
    provider = LiveDashboardDataProvider()

    # 1. KPIs fallback test
    kpis = provider.get_kpis()
    assert "avg_temp_c" in kpis
    assert "data_completeness_pct" in kpis

    # 2. Temperature trend
    temp_df = provider.get_temperature_trend()
    assert isinstance(temp_df, pd.DataFrame)
    assert not temp_df.empty

    # 3. Air Quality trend
    aq_df = provider.get_air_quality_trend()
    assert isinstance(aq_df, pd.DataFrame)
    assert not aq_df.empty

    # 4. City comparison
    comp_df = provider.get_city_comparison("PM2.5")
    assert isinstance(comp_df, pd.DataFrame)

    # 5. Pollutant breakdown
    breakdown = provider.get_pollutant_breakdown("Delhi")
    assert "pm25" in breakdown
    assert "aqi" in breakdown

    # 6. Rainfall weather
    rain_df = provider.get_rainfall_weather()
    assert isinstance(rain_df, pd.DataFrame)

    # 7. Map snapshot
    map_data = provider.get_map_snapshot()
    assert isinstance(map_data, list)
    assert len(map_data) > 0

    # 8. Pipeline health
    health = provider.get_pipeline_health()
    assert health["status"] == "All Systems Operational"

    # 9. Key insights
    insights = provider.get_key_insights()
    assert len(insights) >= 3

    # 10. Detailed table
    table_df = provider.get_detailed_table()
    assert isinstance(table_df, pd.DataFrame)


def test_cached_provider_contracts():
    """Verify CachedDashboardDataProvider proxies and caches calls properly."""
    from src.dashboard.data.cached_provider import CachedDashboardDataProvider
    demo = DemoDashboardDataProvider()
    cached = CachedDashboardDataProvider(demo)

    assert cached.is_demo_mode() is True
    assert len(cached.get_cities()) >= 5
    assert cached.get_kpis()["avg_temp_c"] == 28.4
    
    # Verify 6-month monthly aggregation contract
    temp_6m = cached.get_temperature_trend(time_range="Last 6 Months")
    assert len(temp_6m) == 6
    assert list(temp_6m["date"]) == ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]

    aq_6m = cached.get_air_quality_trend(time_range="Last 6 Months")
    assert len(aq_6m) == 6
    assert list(aq_6m["date"]) == ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
