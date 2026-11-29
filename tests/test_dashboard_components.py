"""Unit tests for WeatherStream Dashboard UI Components & Charts."""

import pandas as pd
import pytest

from src.dashboard.components.charts import (
    build_air_quality_trend_chart,
    build_city_comparison_bar,
    build_india_map_chart,
    build_rainfall_weather_chart,
    build_temperature_trend_chart,
)
from src.dashboard.config import AQI_COLOR_MAP, DEFAULT_INDIAN_CITIES, PLOTLY_DARK_LAYOUT
from src.dashboard.data.demo_provider import DemoDashboardDataProvider


def test_dashboard_config_tokens():
    """Verify color tokens and default catalogs in config."""
    assert len(DEFAULT_INDIAN_CITIES) >= 10
    assert "Good" in AQI_COLOR_MAP
    assert "Moderate" in AQI_COLOR_MAP
    assert "Very Poor" in AQI_COLOR_MAP
    assert "Severe" in AQI_COLOR_MAP
    assert "paper_bgcolor" in PLOTLY_DARK_LAYOUT


def test_temperature_trend_chart_builder():
    """Verify Plotly figure generation for temperature trends."""
    provider = DemoDashboardDataProvider()
    df = provider.get_temperature_trend()
    fig = build_temperature_trend_chart(df)

    assert fig is not None
    assert len(fig.data) >= 1
    assert fig.data[0].name == "Temperature"
    assert fig.layout.height == 240


def test_air_quality_trend_chart_builder():
    """Verify Plotly figure generation for air quality trends."""
    provider = DemoDashboardDataProvider()
    df = provider.get_air_quality_trend()
    fig = build_air_quality_trend_chart(df)

    assert fig is not None
    assert len(fig.data) >= 1
    assert fig.data[0].name == "PM2.5"
    assert fig.layout.height == 240


def test_city_comparison_bar_builder():
    """Verify Plotly bar chart generation for city comparisons."""
    provider = DemoDashboardDataProvider()
    df = provider.get_city_comparison("Temperature")
    fig = build_city_comparison_bar(df, metric="Temperature")

    assert fig is not None
    assert len(fig.data) == 1
    assert fig.layout.height == 220


def test_rainfall_weather_chart_builder():
    """Verify dual-axis chart generation for rainfall and humidity."""
    provider = DemoDashboardDataProvider()
    df = provider.get_rainfall_weather()
    fig = build_rainfall_weather_chart(df)

    assert fig is not None
    assert len(fig.data) == 2
    assert fig.data[0].name == "Rainfall (mm)"
    assert fig.data[1].name == "Humidity (%)"


def test_india_map_chart_builder():
    """Verify geospatial scattergeo map generation for India."""
    provider = DemoDashboardDataProvider()
    map_data = provider.get_map_snapshot()
    fig = build_india_map_chart(map_data)

    assert fig is not None
    assert len(fig.data) == 1
    assert fig.layout.geo.scope == "asia"
