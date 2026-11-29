"""Plotly Chart Builders for WeatherStream Dashboard.

Implements high-performance interactive visualizations adhering to the dark navy design language.
"""

from typing import Any, Dict, List
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.config import (
    AQI_COLOR_MAP,
    COLOR_BG_CARD,
    COLOR_BORDER,
    COLOR_HUMIDITY,
    COLOR_PM25,
    COLOR_PRECIPITATION,
    COLOR_TEMP,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    PLOTLY_DARK_LAYOUT,
)


def build_temperature_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Create Temperature Trend line chart with rolling average and clean monthly ticks."""
    fig = go.Figure()
    is_monthly = len(df) <= 6

    # Temperature Trace
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["temperature"],
            mode="lines+markers",
            name="Temperature",
            line={"color": COLOR_TEMP, "width": 2.5},
            marker={"size": 6 if is_monthly else 4, "color": COLOR_TEMP},
            fill="tozeroy",
            fillcolor="rgba(245, 158, 11, 0.12)",
            hovertemplate=("<b>Month:</b> %{x}<br><b>Avg Temp:</b> %{y:.1f} °C<extra></extra>"
                           if is_monthly else
                           "<b>Date:</b> %{x}<br><b>Temp:</b> %{y:.1f} °C<extra></extra>"),
        )
    )

    # Rolling Average Trace (only displayed on daily/multi-point views)
    if "rolling_7d" in df.columns and not is_monthly:
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["rolling_7d"],
                mode="lines",
                name="7-Day Avg",
                line={"color": "#fbbf24", "width": 1.8, "dash": "dot"},
                hovertemplate="<b>7-Day Avg:</b> %{y:.1f} °C<extra></extra>",
            )
        )

    layout = dict(PLOTLY_DARK_LAYOUT)
    layout.update({
        "height": 240,
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"size": 11, "color": COLOR_TEXT_SECONDARY},
        },
        "xaxis": {
            **layout["xaxis"],
            "type": "category",
            "categoryorder": "array",
            "categoryarray": df["date"].tolist(),
        },
        "yaxis": {
            **layout["yaxis"],
            "title": {"text": "°C", "font": {"size": 11, "color": COLOR_TEXT_SECONDARY}},
        },
    })
    fig.update_layout(layout)
    return fig


def build_air_quality_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Create PM2.5 Air Quality Trend line chart with rolling average and clean monthly ticks."""
    fig = go.Figure()
    is_monthly = len(df) <= 6

    # PM2.5 Trace
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["pm25"],
            mode="lines+markers",
            name="PM2.5",
            line={"color": COLOR_PM25, "width": 2.5},
            marker={"size": 6 if is_monthly else 4, "color": COLOR_PM25},
            fill="tozeroy",
            fillcolor="rgba(16, 185, 129, 0.12)",
            hovertemplate=("<b>Month:</b> %{x}<br><b>Avg PM2.5:</b> %{y:.1f} µg/m³<extra></extra>"
                           if is_monthly else
                           "<b>Date:</b> %{x}<br><b>PM2.5:</b> %{y:.1f} µg/m³<extra></extra>"),
        )
    )

    # Rolling Average Trace (only displayed on daily/multi-point views)
    if "rolling_7d" in df.columns and not is_monthly:
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["rolling_7d"],
                mode="lines",
                name="7-Day Avg",
                line={"color": "#34d399", "width": 1.8, "dash": "dot"},
                hovertemplate="<b>7-Day Avg:</b> %{y:.1f} µg/m³<extra></extra>",
            )
        )

    layout = dict(PLOTLY_DARK_LAYOUT)
    layout.update({
        "height": 240,
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"size": 11, "color": COLOR_TEXT_SECONDARY},
        },
        "xaxis": {
            **layout["xaxis"],
            "type": "category",
            "categoryorder": "array",
            "categoryarray": df["date"].tolist(),
        },
        "yaxis": {
            **layout["yaxis"],
            "title": {"text": "µg/m³", "font": {"size": 11, "color": COLOR_TEXT_SECONDARY}},
        },
    })
    fig.update_layout(layout)
    return fig


def build_city_comparison_bar(df: pd.DataFrame, metric: str = "Temperature") -> go.Figure:
    """Create horizontal/vertical bar chart for city-to-city comparisons."""
    bar_color = COLOR_TEMP if metric == "Temperature" else (COLOR_PM25 if metric == "PM2.5" else COLOR_HUMIDITY)
    unit = "°C" if metric == "Temperature" else ("µg/m³" if metric == "PM2.5" else "%")

    fig = go.Figure(
        go.Bar(
            x=df["city"],
            y=df["value"],
            marker={
                "color": bar_color,
                "line": {"color": "rgba(255, 255, 255, 0.1)", "width": 1},
                "opacity": 0.9,
            },
            text=df["value"].astype(str),
            textposition="outside",
            textfont={"color": COLOR_TEXT_PRIMARY, "size": 11, "weight": "bold"},
            hovertemplate="<b>%{x}</b>: %{y:.1f} " + unit + "<extra></extra>",
        )
    )

    layout = dict(PLOTLY_DARK_LAYOUT)
    layout.update({
        "height": 220,
        "yaxis": {**layout["yaxis"], "title": {"text": unit, "font": {"size": 10}}},
        "margin": {"l": 20, "r": 20, "t": 20, "b": 20},
    })
    fig.update_layout(layout)
    return fig


def build_rainfall_weather_chart(df: pd.DataFrame) -> go.Figure:
    """Create dual-axis chart showing Rainfall (mm) and Humidity (%)."""
    fig = go.Figure()

    # Rainfall (Bar/Area)
    fig.add_trace(
        go.Bar(
            x=df["date"],
            y=df["rainfall_mm"],
            name="Rainfall (mm)",
            marker_color=COLOR_PRECIPITATION,
            opacity=0.7,
            yaxis="y1",
            hovertemplate="<b>Rainfall:</b> %{y:.1f} mm<extra></extra>",
        )
    )

    # Humidity (Line)
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["humidity_pct"],
            name="Humidity (%)",
            mode="lines+markers",
            line={"color": COLOR_HUMIDITY, "width": 2},
            marker={"size": 4},
            yaxis="y2",
            hovertemplate="<b>Humidity:</b> %{y:.1f}%<extra></extra>",
        )
    )

    layout = dict(PLOTLY_DARK_LAYOUT)
    layout.update({
        "height": 200,
        "xaxis": {
            **layout["xaxis"],
            "type": "category",
            "categoryorder": "array",
            "categoryarray": df["date"].tolist(),
        },
        "yaxis": {
            **layout["yaxis"],
            "title": {"text": "mm", "font": {"size": 10, "color": COLOR_TEXT_SECONDARY}},
        },
        "yaxis2": {
            "title": {"text": "%", "font": {"size": 10, "color": COLOR_HUMIDITY}},
            "overlaying": "y",
            "side": "right",
            "showgrid": False,
            "color": COLOR_HUMIDITY,
        },
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"size": 10, "color": COLOR_TEXT_SECONDARY},
        },
        "margin": {"l": 20, "r": 20, "t": 20, "b": 20},
    })
    fig.update_layout(layout)
    return fig


def build_india_map_chart(locations: List[Dict[str, Any]]) -> go.Figure:
    """Create India geospatial AQI map with color-coded pins."""
    df = pd.DataFrame(locations)
    if df.empty:
        df = pd.DataFrame([{"city": "Delhi", "lat": 28.6139, "lon": 77.2090, "aqi": 180, "category": "Poor"}])

    color_seq = [AQI_COLOR_MAP.get(c, "#10b981") for c in df["category"]]

    fig = go.Figure()

    fig.add_trace(
        go.Scattergeo(
            lon=df["lon"],
            lat=df["lat"],
            text=df["city"] + "<br>AQI: " + df["aqi"].astype(str) + " (" + df["category"] + ")",
            mode="markers",
            marker={
                "size": 14,
                "color": color_seq,
                "opacity": 0.9,
                "line": {"color": "#ffffff", "width": 1.8},
            },
            hovertemplate="<b>%{text}</b><extra></extra>",
        )
    )

    fig.update_geos(
        scope="asia",
        center={"lat": 22.0, "lon": 79.5},
        projection_scale=4.2,
        visible=False,
        showcountries=True,
        countrycolor="#1e293b",
        showland=True,
        landcolor="#131c31",
        showocean=True,
        oceancolor="#0b111e",
        showlakes=True,
        lakecolor="#0b111e",
        bgcolor="rgba(0,0,0,0)",
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=220,
    )
    return fig


def render_pollutant_gauges(breakdown: Dict[str, Any]) -> None:
    """Render circular donut rings for PM2.5, NO2, PM10, and AQI."""
    pm25 = breakdown.get("pm25", 34.8)
    no2 = breakdown.get("no2", 68.2)
    pm10 = breakdown.get("pm10", 18.4)
    aqi = breakdown.get("aqi", 78)
    category = breakdown.get("aqi_category", "Moderate")

    aqi_color = AQI_COLOR_MAP.get(category, "#eab308")

    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-around; align-items: center; padding: 10px 0;">
            <div>
                <div class="circular-gauge" style="border-color: #10b981;">
                    <div class="gauge-val">{pm25}</div>
                </div>
                <div class="gauge-label">PM2.5<br><span style="color:#64748b; font-size:0.65rem;">µg/m³</span></div>
            </div>
            <div>
                <div class="circular-gauge" style="border-color: #38bdf8;">
                    <div class="gauge-val">{no2}</div>
                </div>
                <div class="gauge-label">NO₂<br><span style="color:#64748b; font-size:0.65rem;">µg/m³</span></div>
            </div>
            <div>
                <div class="circular-gauge" style="border-color: #a855f7;">
                    <div class="gauge-val">{pm10}</div>
                </div>
                <div class="gauge-label">PM10<br><span style="color:#64748b; font-size:0.65rem;">µg/m³</span></div>
            </div>
            <div>
                <div class="circular-gauge" style="border-color: {aqi_color}; background: rgba(234, 179, 8, 0.08);">
                    <div class="gauge-val" style="color: {aqi_color};">{aqi}</div>
                </div>
                <div class="gauge-label" style="color: {aqi_color}; font-weight: 600;">{category}<br><span style="color:#64748b; font-size:0.65rem;">AQI Index</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
