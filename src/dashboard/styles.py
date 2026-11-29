"""Custom CSS Styling Injection for WeatherStream Dark Navy Dashboard."""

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
    """Inject polished dark navy styling into the Streamlit app."""
    custom_css = f"""
    <style>
        /* Base page background */
        .stApp {{
            background-color: {COLOR_BG_DARK};
            color: {COLOR_TEXT_PRIMARY};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}

        /* Top header padding reduction */
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }}

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {{
            background-color: #0d1527;
            border-right: 1px solid {COLOR_BORDER};
        }}

        /* Elevated Card Container */
        .ws-card {{
            background-color: {COLOR_BG_CARD};
            border: 1px solid {COLOR_BORDER};
            border-radius: 12px;
            padding: 18px 20px;
            margin-bottom: 16px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
            transition: all 0.2s ease-in-out;
        }}
        .ws-card:hover {{
            border-color: {COLOR_BORDER_ACCENT};
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.35);
        }}

        /* Card Headers */
        .ws-card-title {{
            font-size: 0.95rem;
            font-weight: 600;
            color: {COLOR_TEXT_PRIMARY};
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 12px;
        }}

        /* KPI Metric Container */
        .kpi-container {{
            background-color: {COLOR_BG_CARD};
            border: 1px solid {COLOR_BORDER};
            border-radius: 12px;
            padding: 12px 14px;
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
            min-height: 80px;
        }}
        .kpi-icon-circle {{
            width: 42px;
            height: 42px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            flex-shrink: 0;
        }}
        .kpi-icon-temp {{ background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); }}
        .kpi-icon-humidity {{ background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); }}
        .kpi-icon-pm25 {{ background: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3); }}
        .kpi-icon-shield {{ background: rgba(34, 197, 94, 0.15); color: #22c55e; border: 1px solid rgba(34, 197, 94, 0.3); }}

        .kpi-label {{
            font-size: 0.72rem;
            color: {COLOR_TEXT_SECONDARY};
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 2px;
            white-space: nowrap;
        }}
        .kpi-value {{
            font-size: 1.35rem;
            font-weight: 700;
            color: {COLOR_TEXT_PRIMARY};
            line-height: 1.2;
            white-space: nowrap;
        }}
        .kpi-delta {{
            font-size: 0.7rem;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 3px;
            margin-top: 2px;
            white-space: nowrap;
        }}
        .delta-positive {{ color: #10b981; }}
        .delta-negative {{ color: #ef4444; }}
        .delta-neutral {{ color: {COLOR_TEXT_SECONDARY}; }}

        /* Status Pills */
        .status-pill {{
            font-size: 0.75rem;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 9999px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}
        .pill-live {{
            background: rgba(34, 197, 94, 0.15);
            color: #22c55e;
            border: 1px solid rgba(34, 197, 94, 0.3);
        }}
        .pill-demo {{
            background: rgba(245, 158, 11, 0.15);
            color: #f59e0b;
            border: 1px solid rgba(245, 158, 11, 0.3);
        }}

        /* Circular Pollutant Gauge */
        .circular-gauge {{
            width: 72px;
            height: 72px;
            border-radius: 50%;
            border: 4px solid #1e293b;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            margin: 0 auto 6px auto;
        }}
        .gauge-val {{
            font-size: 1.05rem;
            font-weight: 700;
            color: {COLOR_TEXT_PRIMARY};
        }}
        .gauge-label {{
            font-size: 0.7rem;
            color: {COLOR_TEXT_SECONDARY};
            text-align: center;
        }}

        /* Subtle scrollbar */
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: {COLOR_BG_DARK};
        }}
        ::-webkit-scrollbar-thumb {{
            background: #1e293b;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #334155;
        }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)
