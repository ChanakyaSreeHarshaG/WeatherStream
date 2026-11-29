"""Pipeline Health Widget Component for Medallion Lakehouse Observability."""

import plotly.graph_objects as go
import streamlit as st
from typing import Dict, Any

from src.dashboard.config import PLOTLY_DARK_LAYOUT


def render_pipeline_health_widget(health_data: Dict[str, Any]) -> None:
    """Render the compact Medallion Lakehouse status widget."""
    status_label = health_data.get("status", "All Systems Operational")
    stages = health_data.get("stages", [
        {"name": "Data Ingestion (Bronze)", "status": "Operational", "active": True},
        {"name": "Data Processing (Silver)", "status": "Operational", "active": True},
        {"name": "Analytics Ready (Gold)", "status": "Operational", "active": True},
    ])
    throughput = health_data.get("throughput", [30, 45, 60, 75, 88, 92, 98])

    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="font-size: 0.9rem; font-weight: 600; color: #f8fafc;">Pipeline Health</span>
            <span class="status-pill pill-live" style="font-size: 0.7rem; padding: 2px 8px;">✔ {status_label}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_stages, col_chart = st.columns([1.1, 0.9])

    with col_stages:
        for stg in stages:
            st.markdown(
                f"""
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 0.8rem; color: #cbd5e1;">
                    <span style="color: #22c55e;">✔</span>
                    <span>{stg['name']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_chart:
        # Mini throughput bar chart
        fig = go.Figure(
            go.Bar(
                x=[f"T{i}" for i in range(len(throughput))],
                y=throughput,
                marker={
                    "color": "#10b981",
                    "opacity": 0.85,
                },
                hoverinfo="none",
            )
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({
            "height": 75,
            "margin": {"l": 0, "r": 0, "t": 0, "b": 0},
            "xaxis": {"visible": False},
            "yaxis": {"visible": False},
        })
        fig.update_layout(layout)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
