"""Air Quality Analytics Page for Criteria Pollutants & Environmental Health."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.config import AQI_COLOR_MAP, COLOR_PM25, PLOTLY_DARK_LAYOUT
from src.dashboard.data.base_provider import BaseDashboardDataProvider


def render_air_quality_page(provider: BaseDashboardDataProvider, city: str, time_range: str, view: str) -> None:
    """Render comprehensive air quality analytics."""
    st.markdown("### 🍃 Criteria Air Pollutants & Environmental Health")
    st.caption("Continuous ground station telemetry calibrated from OpenAQ v3 (CPCB & State Pollution Control Boards).")

    df = provider.get_detailed_table(city=city, time_range=time_range)
    if df.empty:
        st.warning("No air quality telemetry available for the selected filters.")
        return

    # Top KPI Metrics Row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        avg_pm25 = round(df["PM2.5 (µg/m³)"].mean(), 1)
        st.metric("Mean PM2.5", f"{avg_pm25} µg/m³")
    with c2:
        avg_pm10 = round(df["PM10 (µg/m³)"].mean(), 1)
        st.metric("Mean PM10", f"{avg_pm10} µg/m³")
    with c3:
        avg_aqi = int(df["AQI"].mean())
        st.metric("Mean AQI Index", f"{avg_aqi}")
    with c4:
        max_aqi = int(df["AQI"].max())
        st.metric("Peak AQI Recorded", f"{max_aqi}")

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    col_aq1, col_aq2 = st.columns(2)

    with col_aq1:
        st.subheader("📊 Particulate Matter Comparison (PM2.5 vs PM10)")
        fig_pm = px.scatter(
            df,
            x="PM2.5 (µg/m³)",
            y="PM10 (µg/m³)",
            color="Category" if "Category" in df.columns else None,
            color_discrete_map=AQI_COLOR_MAP,
            hover_data=["City"],
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({"height": 320})
        fig_pm.update_layout(layout)
        st.plotly_chart(fig_pm, use_container_width=True, config={"displayModeBar": False})

    with col_aq2:
        st.subheader("⭕ AQI Category Distribution")
        cat_counts = df["Category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]

        fig_pie = px.pie(
            cat_counts,
            values="Count",
            names="Category",
            color="Category",
            color_discrete_map=AQI_COLOR_MAP,
            hole=0.45,
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({"height": 320})
        fig_pie.update_layout(layout)
        st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
