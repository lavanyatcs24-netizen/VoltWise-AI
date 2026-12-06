import streamlit as st

from components.ui import render_empty_state, render_page_header, render_panel_heading


def render_trip_planner():
    render_page_header(
        "VOLTWISE AI  /  ROUTE ENERGY",
        "Trip Planner",
        "Estimate route energy using your inputs. This is a transparent arithmetic estimate, not an ML range prediction.",
        "simulation",
    )

    input_column, result_column = st.columns([0.9, 1.1], gap="medium")
    with input_column:
        with st.container(border=True, key="voltwise-panel-trip-planner-1"):
            render_panel_heading("Trip assumptions", "Set the vehicle and route inputs used by the calculation.")
            distance_km = st.number_input("Trip distance (km)", min_value=1.0, max_value=3000.0, value=120.0, step=10.0)
            capacity_kwh = st.number_input("Usable battery capacity (kWh)", min_value=5.0, max_value=250.0, value=75.0, step=1.0)
            starting_soc = st.number_input("Starting SOC (%)", min_value=0.0, max_value=100.0, value=78.0, step=1.0)
            reserve_soc = st.number_input("Desired reserve SOC (%)", min_value=0.0, max_value=80.0, value=10.0, step=1.0)
            consumption = st.number_input(
                "Energy consumption (kWh / 100 km)",
                min_value=1.0,
                max_value=100.0,
                value=18.0,
                step=0.5,
                help="Use a measured or manufacturer-provided consumption value for a better estimate.",
            )

    with result_column:
        with st.container(border=True, key="voltwise-panel-trip-planner-2"):
            render_panel_heading("Route energy estimate", "Derived only from the assumptions entered on this page.")
            if starting_soc <= reserve_soc:
                st.error("Starting SOC must be greater than the selected reserve SOC.")
                render_empty_state("No estimate calculated", "Adjust the SOC or reserve inputs to continue.")
            else:
                available_energy = capacity_kwh * (starting_soc - reserve_soc) / 100
                required_energy = distance_km * consumption / 100
                remaining_soc = starting_soc - (required_energy / capacity_kwh * 100)
                estimated_range = available_energy / consumption * 100
                feasible = required_energy <= available_energy

                st.metric("Estimated route energy", f"{required_energy:.1f} kWh")
                st.metric("Estimated arrival SOC", f"{remaining_soc:.1f}%" if remaining_soc >= 0 else "Below 0%")
                st.metric("Estimated range to selected reserve", f"{estimated_range:.0f} km")
                st.progress(
                    min(max(remaining_soc / 100, 0), 1),
                    text=f"Estimated arrival SOC: {remaining_soc:.1f}%",
                )
                if feasible:
                    st.success("The energy balance is within the selected reserve assumption.")
                else:
                    st.warning(
                        "The entered route energy exceeds the selected reserve budget. "
                        "A routing or charging-stop service is not connected."
                    )
                st.write(
                    f"Available above reserve: **{available_energy:.1f} kWh**  \n"
                    f"Calculation: {distance_km:.0f} km × {consumption:.1f} kWh / 100 km."
                )

    st.caption(
        "Does not account for speed, weather, terrain, HVAC, payload, traffic, "
        "battery conditioning or vehicle-specific range behavior."
    )
