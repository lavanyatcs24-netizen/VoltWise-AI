from pathlib import Path

import streamlit as st

from components.navigation import build_navigation
from components.styles import load_styles
from pages.ai_intelligence import render_ai_intelligence
from pages.analytics import render_battery_analytics
from pages.data_models import render_data_models
from pages.dashboard import render_dashboard
from pages.digital_twin import render_digital_twin
from pages.model_evaluation import render_model_evaluation
from pages.reports import render_reports
from pages.smart_charging import render_smart_charging
from pages.thermal_intelligence import render_thermal_intelligence
from pages.trip_planner import render_trip_planner

st.set_page_config(
    page_title="VOLTWISE AI | Battery Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_styles()

assets = Path(__file__).parent / "assets"
st.logo(
    str(assets / "voltwise-logo.svg"),
    size="large",
    icon_image=str(assets / "voltwise-mark.svg"),
)

page = build_navigation(
    [
        ("Command Center", "command-center", ":material/dashboard:", render_dashboard),
        ("Battery Analytics", "battery-analytics", ":material/monitoring:", render_battery_analytics),
        ("AI Intelligence", "ai-intelligence", ":material/psychology:", render_ai_intelligence),
        ("Thermal Intelligence", "thermal-intelligence", ":material/device_thermostat:", render_thermal_intelligence),
        ("Smart Charging", "smart-charging", ":material/ev_charger:", render_smart_charging),
        ("Trip Planner", "trip-planner", ":material/route:", render_trip_planner),
        ("Battery Digital Twin", "battery-digital-twin", ":material/model_training:", render_digital_twin),
        ("Data & Models", "data-models", ":material/database:", render_data_models),
        ("Model Evaluation", "model-evaluation", ":material/assessment:", render_model_evaluation),
        ("Reports", "reports", ":material/description:", render_reports),
    ]
)
page.run()
