import importlib.util
from datetime import datetime

import pandas as pd
import streamlit as st

from components.data_access import select_observation_source
from components.ui import render_empty_state, render_page_header, render_panel_heading


def _report_rows(source):
    rows = [
        {
            "section": "provenance",
            "field": "data_source",
            "value": source["mode"],
        },
        {
            "section": "provenance",
            "field": "dataset",
            "value": source["name"] or "Not supplied",
        },
        {
            "section": "report",
            "field": "generated_at",
            "value": datetime.now().astimezone().isoformat(timespec="seconds"),
        },
    ]
    data = source.get("data") or {}
    battery = data.get("battery") or {}
    for field in ("battery_id", "soc_pct", "soh_pct", "temperature_c", "estimated_range_km", "condition"):
        if battery.get(field) is not None:
            rows.append({"section": "battery", "field": field, "value": battery[field]})
    prediction = data.get("prediction")
    if prediction:
        for field in ("status", "model_name", "generated_at", "soh_pct", "rul_cycles"):
            if prediction.get(field) is not None:
                rows.append({"section": "prediction", "field": field, "value": prediction[field]})
    charging = data.get("charging") or {}
    if charging.get("recommendation"):
        rows.append(
            {
                "section": "backend_recommendation",
                "field": "charging",
                "value": charging["recommendation"],
            }
        )
    report = pd.DataFrame(rows)
    report["value"] = report["value"].astype(str)
    return report


def render_reports():
    source = select_observation_source("reports_source")
    render_page_header(
        "VOLTWISE AI  /  EXPORTS",
        "Reports",
        "Generate source-labelled summaries and downloadable CSV extracts.",
        source["mode"],
    )
    if source["frame"] is None:
        render_empty_state("Report data unavailable", "Select an available source before generating a report.")
        return

    report = _report_rows(source)
    history = source["frame"].copy()
    with st.container(border=True, key="voltwise-panel-reports-1"):
        render_panel_heading("Battery health summary", "Only values present in the selected source are included.")
        st.dataframe(report, width="stretch", hide_index=True)
        prediction = (source.get("data") or {}).get("prediction")
        if prediction:
            st.write(
                f'Model output: **{prediction.get("status", "status not supplied")}** · '
                f'{prediction.get("model_name", "model not identified")}'
            )
        else:
            render_empty_state(
                "No prediction summary",
                "A prediction summary will appear only when model results are returned by the backend.",
            )
        charging = (source.get("data") or {}).get("charging") or {}
        if charging.get("recommendation"):
            st.write("**Backend recommendation**")
            st.write(charging["recommendation"])
        else:
            st.caption("No recommendation was included in this report because none was supplied.")

        generated = datetime.now().strftime("%Y%m%d-%H%M%S")
        st.download_button(
            "Download summary CSV",
            data=report.to_csv(index=False).encode("utf-8"),
            file_name=f"voltwise-summary-{generated}.csv",
            mime="text/csv",
            key="download_report_summary",
        )
        if not history.empty:
            st.download_button(
                "Download selected history CSV",
                data=history.to_csv(index=False).encode("utf-8"),
                file_name=f"voltwise-history-{generated}.csv",
                mime="text/csv",
                key="download_report_history",
            )

    with st.container(border=True, key="voltwise-panel-reports-2"):
        render_panel_heading("PDF export")
        if importlib.util.find_spec("reportlab") is None:
            st.info("PDF export is unavailable with the currently installed dependencies. CSV exports are ready.")
        else:
            st.info("A PDF renderer is present, but PDF report generation is not configured in this phase.")
