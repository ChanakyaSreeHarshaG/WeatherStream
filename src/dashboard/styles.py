"""Custom CSS Styling Injection for Ultra-Premium Dark Navy Executive Dashboard."""

import streamlit as st
from src.dashboard.config import (
    COLOR_BG_CARD,
    COLOR_BORDER,
    COLOR_BORDER_ACCENT,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_BG_DARK,
)


def apply_custom_styles() -> None:
    """Inject polished dark navy executive glassmorphic styling into Streamlit."""
    custom_css = """
    <style>
        /* Base page background */
        .stApp {
            background-color: #080d1a;
            color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Roboto, sans-serif;
        }

        /* Top header padding reduction */
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #0b1120;
            border-right: 1px solid rgba(255, 255, 255, 0.06);
        }

        /* Streamlit Selectbox Overrides for Sleek Dark Pills */
        div[data-baseweb="select"] {
            background-color: #111a2e !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 20px !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
            transition: all 0.2s ease;
        }
        div[data-baseweb="select"]:hover {
            border-color: rgba(56, 189, 248, 0.4) !important;
        }
        div[data-baseweb="select"] > div {
            background-color: transparent !important;
            color: #f8fafc !important;
            border-radius: 20px !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
        }
        div[data-baseweb="select"] svg {
            fill: #94a3b8 !important;
        }
        ul[data-baseweb="menu"] {
            background-color: #111a2e !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 12px !important;
        }
        li[data-baseweb="menu-item"] {
            color: #e2e8f0 !important;
            font-size: 0.85rem !important;
        }
        li[data-baseweb="menu-item"]:hover {
            background-color: #1e293b !important;
            color: #38bdf8 !important;
        }

        /* Hide Streamlit Label Clutter */
        div[data-testid="stWidgetLabel"] label {
            font-size: 0.75rem !important;
            color: #94a3b8 !important;
            font-weight: 600 !important;
            letter-spacing: 0.5px !important;
            text-transform: uppercase !important;
            margin-bottom: 4px !important;
        }

        /* Ultra-Premium Glassmorphic Card Container */
        .ws-card {
            background: linear-gradient(180deg, #121b2f 0%, #0c1322 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 16px;
            padding: 18px 22px;
            margin-bottom: 16px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
            transition: all 0.25s ease-in-out;
        }
        .ws-card:hover {
            border-color: rgba(56, 189, 248, 0.25);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
        }

        /* Card Headers */
        .ws-card-title {
            font-size: 0.95rem;
            font-weight: 600;
            color: #f8fafc;
            display: flex;
            align-items: center;
            gap: 8px;
            letter-spacing: -0.2px;
        }

        /* KPI Metric Container */
        .kpi-container {
            background: linear-gradient(180deg, #121b2f 0%, #0d1526 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 16px;
            padding: 16px 18px;
            display: flex;
            align-items: center;
            gap: 14px;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.3);
            min-height: 84px;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .kpi-container:hover {
            transform: translateY(-2px);
            border-color: rgba(56, 189, 248, 0.3);
        }

        .kpi-icon-circle {
            width: 44px;
            height: 44px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            flex-shrink: 0;
        }
        .kpi-icon-temp { background: rgba(245, 158, 11, 0.12); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.25); }
        .kpi-icon-humidity { background: rgba(56, 189, 248, 0.12); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.25); }
        .kpi-icon-pm25 { background: rgba(16, 185, 129, 0.12); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.25); }
        .kpi-icon-shield { background: rgba(34, 197, 94, 0.12); color: #22c55e; border: 1px solid rgba(34, 197, 94, 0.25); }

        .kpi-label {
            font-size: 0.72rem;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            font-weight: 600;
            margin-bottom: 2px;
            white-space: nowrap;
        }
        .kpi-value {
            font-size: 1.45rem;
            font-weight: 700;
            color: #f8fafc;
            line-height: 1.2;
            letter-spacing: -0.5px;
            white-space: nowrap;
        }
        .kpi-delta {
            font-size: 0.72rem;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 4px;
            margin-top: 2px;
            white-space: nowrap;
        }
        .delta-positive { color: #10b981; }
        .delta-negative { color: #ef4444; }
        .delta-neutral { color: #94a3b8; }

        /* Status Pills */
        .status-pill {
            font-size: 0.75rem;
            font-weight: 600;
            padding: 4px 12px;
            border-radius: 9999px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }
        .pill-live {
            background: rgba(34, 197, 94, 0.12);
            color: #22c55e;
            border: 1px solid rgba(34, 197, 94, 0.25);
        }
        .pill-demo {
            background: rgba(245, 158, 11, 0.12);
            color: #f59e0b;
            border: 1px solid rgba(245, 158, 11, 0.25);
        }

        /* Circular Pollutant Gauge */
        .circular-gauge {
            width: 76px;
            height: 76px;
            border-radius: 50%;
            border: 4px solid #1e293b;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            margin: 0 auto 8px auto;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }
        .gauge-val {
            font-size: 1.15rem;
            font-weight: 700;
            color: #f8fafc;
            line-height: 1;
        }
        .gauge-label {
            font-size: 0.72rem;
            color: #94a3b8;
            text-align: center;
            font-weight: 500;
        }

        /* Subtle scrollbar */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        ::-webkit-scrollbar-track {
            background: #080d1a;
        }
        ::-webkit-scrollbar-thumb {
            background: #1e293b;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #334155;
        }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)
