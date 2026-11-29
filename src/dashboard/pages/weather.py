"""Weather Analytics Page for Meteorological Deep-Dive."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.config import COLOR_TEMP, COLOR_HUMIDITY, COLOR_PRESSURE, COLOR_WIND, PLOTLY_DARK_LAYOUT
from src.dashboard.data.base_provider import BaseDashboardDataProvider


def render_weather_page(provider: BaseDashboardDataProvider, city: str, time_range: str, view: str) -> None:
    """Render comprehensive weather analytics."""
    st.markdown("### ⛅ Meteorological Analytics & Physics")
    st.caption("Atmospheric dynamics derived from Open-Meteo numerical weather prediction models.")

    df = provider.get_detailed_table(city=city, time_range=time_range)
    if df.empty:
        st.warning("No weather telemetry available for the selected filters.")
        return

    # Top KPI Metrics Row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        avg_temp = round(df["Temperature (°C)"].mean(), 1)
        st.metric("Mean Temperature", f"{avg_temp} °C")
    with c2:
        avg_hum = round(df["Humidity (%)"].mean(), 1)
        st.metric("Mean Humidity", f"{avg_hum} %")
    with c3:
        max_temp = round(df["Temperature (°C)"].max(), 1)
        st.metric("Peak Temperature", f"{max_temp} °C")
    with c4:
        min_temp = round(df["Temperature (°C)"].min(), 1)
        st.metric("Minimum Temperature", f"{min_temp} °C")

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    # Charts Grid
    col_w1, col_w2 = st.columns(2)

    with col_w1:
        st.subheader("🌡️ Temperature Distribution")
        fig_hist = px.histogram(
            df,
            x="Temperature (°C)",
            nbins=20,
            color_discrete_sequence=[COLOR_TEMP],
            marginal="box",
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({"height": 320})
        fig_hist.update_layout(layout)
        st.plotly_chart(fig_hist, use_container_width=True, config={"displayModeBar": False})

    with col_w2:
        st.subheader("💧 Humidity vs. Temperature Correlation")
        fig_scatter = px.scatter(
            df,
            x="Temperature (°C)",
            y="Humidity (%)",
            color="City" if "City" in df.columns else None,
            trendline="ols",
            color_discrete_sequence=px.colors.qualitative.Prism,
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({"height": 320})
        fig_scatter.update_layout(layout)
        st.plotly_chart(fig_scatter, use_container_width=True, config={"displayModeBar": False})
