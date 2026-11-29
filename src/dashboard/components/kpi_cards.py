"""KPI Metric Cards Component matching WeatherStream visual design reference."""

import streamlit as st
from typing import Dict, Any


def render_kpi_cards(kpi_data: Dict[str, Any]) -> None:
    """Render the 4 prominent KPI metric cards across the top row."""
    col1, col2, col3, col4 = st.columns(4)

    # 1. Temperature Card
    with col1:
        temp_val = kpi_data.get("avg_temp_c", 28.4)
        temp_delta = kpi_data.get("temp_delta", "+1.8°C vs previous")
        is_pos = "+" in temp_delta
        arrow = "▲" if is_pos else "▼"
        delta_class = "delta-positive" if is_pos else "delta-neutral"
        st.markdown(
            f"""
            <div class="kpi-container">
                <div class="kpi-icon-circle kpi-icon-temp">🌡️</div>
                <div>
                    <div class="kpi-label">Avg Temperature</div>
                    <div class="kpi-value">{temp_val}°C</div>
                    <div class="kpi-delta {delta_class}">{arrow} {temp_delta}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 2. Humidity Card
    with col2:
        hum_val = kpi_data.get("avg_humidity_pct", 67.0)
        hum_delta = kpi_data.get("humidity_delta", "-2% vs previous")
        is_pos = "+" in hum_delta
        arrow = "▲" if is_pos else "▼"
        delta_class = "delta-positive" if is_pos else "delta-neutral"
        st.markdown(
            f"""
            <div class="kpi-container">
                <div class="kpi-icon-circle kpi-icon-humidity">💧</div>
                <div>
                    <div class="kpi-label">Avg Humidity</div>
                    <div class="kpi-value">{int(hum_val)}%</div>
                    <div class="kpi-delta {delta_class}">{arrow} {hum_delta}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 3. PM2.5 Card (Air Quality: decrease is positive/green, increase is negative/red)
    with col3:
        pm_val = kpi_data.get("avg_pm25", 34.8)
        pm_delta = kpi_data.get("pm25_delta", "-8% vs previous")
        is_pos = "+" in pm_delta
        arrow = "▲" if is_pos else "▼"
        delta_class = "delta-negative" if is_pos else "delta-positive"
        st.markdown(
            f"""
            <div class="kpi-container">
                <div class="kpi-icon-circle kpi-icon-pm25">🍃</div>
                <div>
                    <div class="kpi-label">Avg PM2.5</div>
                    <div class="kpi-value">{pm_val} <span style="font-size: 0.9rem; font-weight: 500; color: #94a3b8;">µg/m³</span></div>
                    <div class="kpi-delta {delta_class}">{arrow} {pm_delta}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 4. Data Completeness Card
    with col4:
        comp_val = kpi_data.get("data_completeness_pct", 96.8)
        status_label = kpi_data.get("completeness_status", "Excellent")
        st.markdown(
            f"""
            <div class="kpi-container">
                <div class="kpi-icon-circle kpi-icon-shield">🛡️</div>
                <div>
                    <div class="kpi-label">Data Completeness</div>
                    <div class="kpi-value">{comp_val}%</div>
                    <div class="kpi-delta delta-positive">✔ {status_label}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
