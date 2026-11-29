"""Environmental Overview Page (Primary Design Reference Match)."""

import streamlit as st

from src.dashboard.components.charts import (
    build_air_quality_trend_chart,
    build_city_comparison_bar,
    build_india_map_chart,
    build_rainfall_weather_chart,
    build_temperature_trend_chart,
    render_pollutant_gauges,
)
from src.dashboard.components.kpi_cards import render_kpi_cards
from src.dashboard.components.pipeline_widget import render_pipeline_health_widget
from src.dashboard.data.base_provider import BaseDashboardDataProvider


def render_overview_page(provider: BaseDashboardDataProvider, city: str, time_range: str, view: str) -> None:
    """Render the primary environmental overview dashboard matching reference image."""
    
    # 1. Top KPI Row (4 Cards)
    kpis = provider.get_kpis(city=city, time_range=time_range)
    render_kpi_cards(kpis)

    st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

    # 2. Middle Row: Two Large Trend Charts
    col_temp, col_aq = st.columns(2)

    with col_temp:
        st.markdown(
            """
            <div class="ws-card">
                <div class="ws-card-title">
                    <span style="color: #f59e0b;">🌡️</span>
                    <span>Temperature Trend</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        temp_df = provider.get_temperature_trend(city=city, time_range=time_range, view=view)
        fig_temp = build_temperature_trend_chart(temp_df)
        st.plotly_chart(fig_temp, use_container_width=True, config={"displayModeBar": False})

    with col_aq:
        st.markdown(
            """
            <div class="ws-card">
                <div class="ws-card-title">
                    <span style="color: #10b981;">🍃</span>
                    <span>Air Quality Trend</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        aq_df = provider.get_air_quality_trend(city=city, time_range=time_range, view=view)
        fig_aq = build_air_quality_trend_chart(aq_df)
        st.plotly_chart(fig_aq, use_container_width=True, config={"displayModeBar": False})

    st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

    # 3. Bottom Grid: 3 Columns x 2 Modules
    col_b1, col_b2, col_b3 = st.columns([1.1, 1.1, 1.0])

    # Column 1: India Map + Air Quality Radial Gauges
    with col_b1:
        # India Map Card
        st.markdown(
            """
            <div class="ws-card">
                <div class="ws-card-title">
                    <span>📍</span>
                    <span>India Map - AQI Snapshot</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        map_data = provider.get_map_snapshot()
        fig_map = build_india_map_chart(map_data)
        st.plotly_chart(fig_map, use_container_width=True, config={"displayModeBar": False})

        # Pollutant Details Donut Gauges Card
        st.markdown(
            """
            <div class="ws-card" style="margin-top: 15px;">
                <div class="ws-card-title">
                    <span>⭕</span>
                    <span>Air Quality Details</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        breakdown = provider.get_pollutant_breakdown(city=city)
        render_pollutant_gauges(breakdown)

    # Column 2: City Comparison Bar + Rainfall & Weather
    with col_b2:
        # City Comparison Bar Card
        metric_col1, metric_col2 = st.columns([1.5, 1])
        with metric_col1:
            st.markdown(
                """
                <div class="ws-card">
                    <div class="ws-card-title">
                        <span>📊</span>
                        <span>City Comparison</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with metric_col2:
            comp_metric = st.selectbox(
                "Metric",
                options=["Temperature", "PM2.5", "Humidity"],
                index=0,
                key="ov_comp_metric",
                label_visibility="collapsed",
            )
        
        comp_df = provider.get_city_comparison(metric=comp_metric)
        fig_comp = build_city_comparison_bar(comp_df, metric=comp_metric)
        st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar": False})

        # Rainfall & Weather Dual Axis Card
        st.markdown(
            """
            <div class="ws-card" style="margin-top: 15px;">
                <div class="ws-card-title">
                    <span>🌧️</span>
                    <span>Rainfall & Weather</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        rain_df = provider.get_rainfall_weather(city=city, time_range=time_range)
        fig_rain = build_rainfall_weather_chart(rain_df)
        st.plotly_chart(fig_rain, use_container_width=True, config={"displayModeBar": False})

    # Column 3: Key Insights + Pipeline Health
    with col_b3:
        # Key Insights Card
        st.markdown(
            """
            <div class="ws-card">
                <div class="ws-card-title">
                    <span>💡</span>
                    <span>Key Insights</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        insights = provider.get_key_insights()
        st.markdown(
            f"""
            <div style="background: rgba(255, 255, 255, 0.02); border-radius: 8px; padding: 12px; margin-bottom: 12px;">
                <ul style="padding-left: 18px; margin: 0; font-size: 0.8rem; color: #cbd5e1; line-height: 1.6;">
                    <li><b>{insights[0]}</b></li>
                    <li style="margin-top: 6px;"><b>{insights[1]}</b></li>
                    <li style="margin-top: 6px;">{insights[2]}</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Pipeline Health Card
        st.markdown(
            """
            <div class="ws-card" style="margin-top: 25px;">
            </div>
            """,
            unsafe_allow_html=True,
        )
        health_data = provider.get_pipeline_health()
        render_pipeline_health_widget(health_data)
