import pandas as pd
import streamlit as st

from components.charts import COLORS, make_bar_chart
from components.ui import render_page_header, render_panel_heading


def _scenario_bar(title, labels, values, unit, panel_key):
    frame = pd.DataFrame({"scenario": labels, "value": values})
    with st.container(border=True, key=panel_key):
        render_panel_heading(title, "User-defined scenario arithmetic; not measured battery behavior.")
        figure = make_bar_chart(frame, "scenario", "value", color=COLORS["teal"])
        figure.update_yaxes(title=unit)
        st.plotly_chart(figure, width="stretch", config={"displaylogo": False})


def render_digital_twin():
    render_page_header(
        "VOLTWISE AI  /  WHAT-IF",
        "Battery Digital Twin",
        "Explore transparent charge, temperature and degradation scenarios using assumptions you control.",
        "simulation",
    )
    st.info(
        "This is a user-input scenario calculator, not a validated electrochemical model "
        "or a prediction of a real battery."
    )

    controls, results = st.columns([0.95, 1.05], gap="medium")
    with controls:
        with st.container(border=True, key="voltwise-panel-digital-twin-2"):
            render_panel_heading("Scenario parameters", "Inputs are not read from a vehicle.")
            nominal_capacity = st.number_input("Nominal capacity (kWh)", min_value=5.0, max_value=250.0, value=75.0, step=1.0)
            soh = st.number_input("Assumed starting SOH (%)", min_value=1.0, max_value=100.0, value=94.0, step=1.0)
            starting_soc = st.number_input("Starting SOC (%)", min_value=0.0, max_value=100.0, value=65.0, step=1.0)
            mode = st.selectbox("Scenario operation", ["Charge", "Discharge"])
            power_kw = st.number_input("Assumed power (kW)", min_value=0.1, max_value=500.0, value=7.0, step=0.5)
            duration_hours = st.number_input("Scenario duration (hours)", min_value=0.1, max_value=48.0, value=1.0, step=0.5)
            base_temperature = st.number_input("Starting temperature input (°C)", min_value=-30.0, max_value=100.0, value=25.0, step=1.0)
            temperature_delta = st.number_input(
                "Assumed temperature change (°C)",
                min_value=-50.0,
                max_value=80.0,
                value=0.0,
                step=1.0,
                help="A direct scenario offset only. No thermal response equation is applied.",
            )
            projected_cycles = st.number_input("Scenario cycle count", min_value=0, max_value=100000, value=1000, step=100)
            base_loss = st.number_input("Baseline assumed SOH loss per cycle (percentage points)", min_value=0.0, max_value=1.0, value=0.0002, format="%.5f")
            alternate_loss = st.number_input("Alternate assumed SOH loss per cycle (percentage points)", min_value=0.0, max_value=1.0, value=0.0005, format="%.5f")

    effective_capacity = nominal_capacity * (soh / 100)
    energy_change = power_kw * duration_hours
    soc_change = energy_change / effective_capacity * 100
    if mode == "Charge":
        raw_final_soc = starting_soc + soc_change
    else:
        raw_final_soc = starting_soc - soc_change
    final_soc = min(100.0, max(0.0, raw_final_soc))
    baseline_soh = max(0.0, soh - projected_cycles * base_loss)
    alternate_soh = max(0.0, soh - projected_cycles * alternate_loss)
    scenario_temperature = base_temperature + temperature_delta

    with results:
        with st.container(border=True, key="voltwise-panel-digital-twin-3"):
            render_panel_heading("Scenario outputs", "All values below are calculated from the inputs on this page.")
            result_metrics = st.columns(2)
            with result_metrics[0]:
                st.metric(f"SOC after {mode.lower()}", f"{final_soc:.1f}%")
            with result_metrics[1]:
                st.metric("Energy exchanged", f"{energy_change:.2f} kWh")
            st.progress(final_soc / 100, text=f"Scenario SOC · {final_soc:.1f}%")
            if raw_final_soc != final_soc:
                st.warning("The scenario SOC exceeded the 0–100% display bounds; the result was clipped.")
            st.write(
                f"Effective capacity assumption: **{effective_capacity:.2f} kWh** "
                f"(nominal capacity × entered SOH)."
            )
            st.caption(
                f"Temperature scenario: {base_temperature:.1f}°C "
                f"({temperature_delta:+.1f}°C input offset) = {scenario_temperature:.1f}°C. "
                "This is not a thermal prediction."
            )

    left, right = st.columns(2, gap="medium")
    with left:
        _scenario_bar(
            "Charge / discharge scenario",
            ["Starting SOC", "Scenario SOC"],
            [starting_soc, final_soc],
            "SOC (%)",
            "voltwise-panel-digital-twin-charge",
        )
    with right:
        _scenario_bar(
            "Assumed degradation comparison",
            ["Baseline assumption", "Alternate assumption"],
            [baseline_soh, alternate_soh],
            "SOH (%) after entered cycle count",
            "voltwise-panel-digital-twin-degradation",
        )
    st.caption(
        "The alternate degradation rates and temperature offset are user-defined what-if "
        "assumptions, not literature-backed forecasts or validated battery behavior."
    )
