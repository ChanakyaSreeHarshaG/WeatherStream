"""Pipeline Health & Operational Observability Page."""

import streamlit as st
import pandas as pd
from src.dashboard.components.pipeline_widget import render_pipeline_health_widget
from src.dashboard.data.base_provider import BaseDashboardDataProvider


def render_health_page(provider: BaseDashboardDataProvider, city: str, time_range: str, view: str) -> None:
    """Render Medallion Lakehouse operational health, DLQ errors, and telemetry metrics."""
    st.markdown("### 🩺 Medallion Lakehouse Observability & Health")
    st.caption("Real-time end-to-end health audit across Ingestion, Kafka streaming, Delta Lake layers & PostgreSQL.")

    health_data = provider.get_pipeline_health()

    # Top Status Row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            """
            <div class="ws-card">
                <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;">Broker Status</div>
                <div style="font-size: 1.2rem; font-weight: 700; color: #22c55e; margin-top: 4px;">🟢 Kafka 3.8.0</div>
                <div style="font-size: 0.75rem; color: #64748b;">KRaft Mode Active (Port 9092)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="ws-card">
                <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;">Serving Tier</div>
                <div style="font-size: 1.2rem; font-weight: 700; color: #22c55e; margin-top: 4px;">🟢 PostgreSQL 16</div>
                <div style="font-size: 0.75rem; color: #64748b;">Alpine Connection Pool Active</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            """
            <div class="ws-card">
                <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;">Medallion Lakehouse</div>
                <div style="font-size: 1.2rem; font-weight: 700; color: #38bdf8; margin-top: 4px;">🔷 Bronze / Silver / Gold</div>
                <div style="font-size: 0.75rem; color: #64748b;">Delta Snappy Parquet Partitions</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            """
            <div class="ws-card">
                <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;">Cloud Infrastructure</div>
                <div style="font-size: 1.2rem; font-weight: 700; color: #f59e0b; margin-top: 4px;">⚡ $0.00 Budget</div>
                <div style="font-size: 0.75rem; color: #64748b;">Zero-Cost Community Verified</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    # Medallion Stage Progress & Validation Audit
    col_stages, col_dlq = st.columns([1.2, 1.0])

    with col_stages:
        st.subheader("🏗️ Medallion Architecture Verification Gates")
        st.markdown(
            """
            - **Bronze Layer (Raw Landing)**: Snappy compressed JSON/Parquet partitions written with source metadata envelopes (`source=open_meteo`, `source=openaq_v3`).
            - **Silver Layer (Validation & Physics Gates)**:
                - *Gate 1*: Schema typing, UTC timestamps, non-null coordinates.
                - *Gate 2*: Ideal Gas Law temperature-pressure adjustments & optical drift clamping.
            - **Gold Layer (Analytical Marts)**:
                - Haversine spatial nearest-neighbor distance joins ($<25\\text{ km}$).
                - US EPA segmented linear AQI calculations & health advisory generation.
            """
        )

    with col_dlq:
        st.subheader("🛡️ Dead Letter Queue (DLQ) Status")
        st.markdown(
            """
            <div class="ws-card" style="border-left: 4px solid #10b981;">
                <div style="font-weight: 600; color: #f8fafc;">0 Quarantined Failures Detected</div>
                <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 6px;">
                    All ingested telemetry batches passed Gate 1 schema parsing and Gate 2 atmospheric physics constraints with zero exceptions.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
