import pandas as pd
import streamlit as st

from components.charts import COLORS, make_cell_heatmap, make_histogram_chart, make_temperature_chart
from components.data_access import select_observation_source
from components.ui import render_empty_state, render_page_header, render_panel_heading


def render_thermal_intelligence():
    source = select_observation_source("thermal_source")
    render_page_header(
        "VOLTWISE AI  /  THERMAL",
        "Thermal Intelligence",
        "Review temperature observations and backend-provided thermal diagnostics.",
        source["mode"],
    )
    if source["frame"] is None:
        render_empty_state("Thermal data unavailable", "Select an available data source to continue.")
        return

    frame = source["frame"]
    data = source["data"]
    thermal = data.get("thermal") if data else None
    temperatures = (
        pd.to_numeric(frame["temperature_c"], errors="coerce").dropna()
        if "temperature_c" in frame
        else pd.Series(dtype=float)
    )

    with st.container(border=True, key="voltwise-panel-thermal-intelligence-1"):
        render_panel_heading("Temperature trend", "Source-labelled measurements; no thresholds are inferred.")
        if not temperatures.empty:
            temperature_frame = frame.copy()
            temperature_frame["temperature_c"] = pd.to_numeric(
                temperature_frame["temperature_c"], errors="coerce"
            )
            temperature_frame = temperature_frame.dropna(subset=["temperature_c"])
            st.plotly_chart(
                make_temperature_chart(temperature_frame),
                width="stretch",
                config={"displaylogo": False},
            )
        else:
            render_empty_state("No temperature series", "The selected source does not contain a temperature column.")

    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True, key="voltwise-panel-thermal-intelligence-2"):
            render_panel_heading("Temperature distribution", "Distribution of values present in the selected dataset.")
            if not temperatures.empty:
                st.plotly_chart(
                    make_histogram_chart(temperatures, "Temperature (°C)", COLORS["blue"]),
                    width="stretch",
                    config={"displaylogo": False},
                )
            else:
                render_empty_state("No distribution available", "Upload or connect temperature readings to populate this chart.")

    with right:
        with st.container(border=True, key="voltwise-panel-thermal-intelligence-3"):
            render_panel_heading("Thermal risk & cooling guidance")
            risk = thermal.get("risk") if thermal else None
            recommendations = thermal.get("cooling_recommendations", []) if thermal else []
            if risk:
                st.metric("Backend thermal risk", str(risk.get("label", "Result received")))
                if risk.get("details"):
                    st.write(risk["details"])
            else:
                render_empty_state(
                    "Thermal risk not assessed",
                    "A risk indicator is shown only when returned by a validated backend model.",
                )
            if recommendations:
                st.write("**Backend cooling recommendations**")
                for recommendation in recommendations:
                    st.write(f"• {recommendation}")
            else:
                st.caption("No cooling recommendation was supplied. No advice is inferred from sample temperatures.")

    with st.container(border=True, key="voltwise-panel-thermal-intelligence-4"):
        render_panel_heading("Cell temperature comparison", "Cells are compared only when cell-level readings exist.")
        cells = thermal.get("cells", []) if thermal else []
        if cells:
            cell_frame = pd.DataFrame(cells)
            if {"cell_id", "temperature_c"}.issubset(cell_frame.columns):
                st.plotly_chart(
                    make_cell_heatmap(cell_frame["cell_id"], cell_frame["temperature_c"], "Temperature (°C)"),
                    width="stretch",
                    config={"displaylogo": False},
                )
            else:
                st.warning("The backend cell readings did not include cell_id and temperature_c.")
        elif {"cell_id", "temperature_c"}.issubset(frame.columns):
            cell_frame = frame[["cell_id", "temperature_c"]].dropna()
            if not cell_frame.empty:
                grouped = cell_frame.groupby("cell_id")["temperature_c"].mean()
                st.plotly_chart(
                    make_cell_heatmap(grouped.index, grouped.values, "Mean temperature (°C)"),
                    width="stretch",
                    config={"displaylogo": False},
                )
            else:
                render_empty_state("Cell readings unavailable", "No cell-level temperature values were found.")
        else:
            render_empty_state("No cell-level readings", "The selected source has no cell-level temperature data.")
        if thermal and thermal.get("alerts"):
            st.write("**Thermal alerts returned by the backend**")
            st.dataframe(pd.DataFrame(thermal["alerts"]), width="stretch", hide_index=True)
