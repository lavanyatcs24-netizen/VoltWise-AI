from datetime import datetime

import streamlit as st

from components.data_access import load_backend_data_or_report
from components.ui import render_empty_state, render_page_header, render_panel_heading


def render_smart_charging():
    data = load_backend_data_or_report()
    charging = (data or {}).get("charging") or {}

    render_page_header(
        "VOLTWISE AI  /  CHARGE PLANNING",
        "Smart Charging",
        "Compare charging scenarios from your inputs. This planner does not control a charger.",
        "simulation",
    )
    if data is None:
        st.caption("Backend recommendation service is unavailable; the input-based scenario comparison remains available.")

    settings_column, output_column = st.columns([0.95, 1.05], gap="medium")
    with settings_column:
        with st.container(border=True, key="voltwise-panel-smart-charging-1"):
            render_panel_heading("Charging inputs", "Example assumptions are editable; confirm against charger specifications.")
            capacity_kwh = st.number_input("Battery capacity (kWh)", min_value=5.0, max_value=250.0, value=75.0, step=1.0)
            start_soc = st.number_input("Starting SOC (%)", min_value=0.0, max_value=100.0, value=35.0, step=1.0)
            target_soc = st.number_input("Target SOC (%)", min_value=0.0, max_value=100.0, value=80.0, step=1.0)
            efficiency_pct = st.number_input(
                "Assumed charging efficiency (%)",
                min_value=50.0,
                max_value=100.0,
                value=92.0,
                step=1.0,
                help="User-entered scenario assumption, not measured charger efficiency.",
            )
            battery_temperature = st.number_input("Battery temperature input (°C)", min_value=-30.0, max_value=80.0, value=25.0, step=1.0)
            ac_power = st.number_input("AC charging power (kW)", min_value=0.1, max_value=100.0, value=7.2, step=0.5)
            dc_power = st.number_input("DC charging power (kW)", min_value=0.1, max_value=500.0, value=50.0, step=1.0)
            tariff = st.number_input(
                "Electricity tariff per kWh",
                min_value=0.0,
                max_value=100.0,
                value=0.20,
                step=0.01,
                help="Example tariff only; enter your actual rate and currency below.",
            )
            currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "INR", "CAD", "AUD"])
            schedule_date = st.date_input("Planning date", value=datetime.now().date())
            schedule_time = st.time_input("Planning time", value=datetime.now().replace(second=0, microsecond=0).time())

    with output_column:
        with st.container(border=True, key="voltwise-panel-smart-charging-2"):
            render_panel_heading("Scenario comparison", "Arithmetic estimates; actual charge curves are vehicle/charger specific.")
            if target_soc <= start_soc:
                st.warning("Target SOC must be greater than starting SOC to estimate a charge session.")
                render_empty_state("No charge energy required", "Increase target SOC above the starting SOC.")
            else:
                battery_energy = capacity_kwh * (target_soc - start_soc) / 100
                grid_energy = battery_energy / (efficiency_pct / 100)
                st.metric("Energy added to battery (scenario)", f"{battery_energy:.1f} kWh")
                st.metric("Estimated grid energy", f"{grid_energy:.1f} kWh")
                ac_hours = grid_energy / ac_power
                dc_hours = grid_energy / dc_power
                st.dataframe(
                    [
                        {
                            "Scenario": "AC input",
                            "User-entered power (kW)": ac_power,
                            "Estimated time (h)": round(ac_hours, 2),
                            f"Estimated cost ({currency})": round(grid_energy * tariff, 2),
                        },
                        {
                            "Scenario": "DC input",
                            "User-entered power (kW)": dc_power,
                            "Estimated time (h)": round(dc_hours, 2),
                            f"Estimated cost ({currency})": round(grid_energy * tariff, 2),
                        },
                    ],
                    width="stretch",
                    hide_index=True,
                )
                st.caption(
                    f"Planning window: {schedule_date.isoformat()} at {schedule_time.strftime('%H:%M')} · "
                    f"Temperature input: {battery_temperature:.1f} °C."
                )

    with st.container(border=True, key="voltwise-panel-smart-charging-3"):
        render_panel_heading("Backend recommendations & degradation trade-offs")
        if charging.get("recommendation"):
            st.write(charging["recommendation"])
            if charging.get("explanation"):
                st.caption(charging["explanation"])
        else:
            render_empty_state(
                "Optimization service not connected",
                "No battery-specific charging recommendation or degradation trade-off was supplied. "
                "The temperature input is not used to infer a safety decision.",
            )
        if charging.get("degradation_tradeoff"):
            st.write(charging["degradation_tradeoff"])
    st.caption("Scenario estimates are not charging instructions. No physical charger control is implemented.")
