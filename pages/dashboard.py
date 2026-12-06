from html import escape

import pandas as pd
import streamlit as st

from components.charts import COLORS, make_line_chart, make_soh_chart, make_temperature_chart
from components.ui import (
    render_empty_state,
    render_metric_card,
    render_page_header,
    render_panel_heading,
    set_battery_context,
)
from services.battery_data import BatteryAPIError, load_dashboard_data


def _display_value(value, precision=1):
    return "Unavailable" if value is None else f"{value:,.{precision}f}"


def _latest_record(history):
    if "timestamp" not in history or history["timestamp"].dropna().empty:
        return None
    return history["timestamp"].dropna().max().strftime("%b %d, %Y %H:%M")


def _render_history_chart(title, caption, history, fields, y_title, color):
    with st.container(border=True, key="voltwise-panel-dashboard-1"):
        render_panel_heading(title, caption)
        field = next((name for name in fields if name in history.columns), None)
        if field is None:
            render_empty_state(
                "History unavailable",
                "No compatible measurements were supplied for this view.",
            )
        else:
            values = pd.to_numeric(history[field], errors="coerce")
            if values.dropna().empty:
                render_empty_state(
                    "History unavailable",
                    "The selected source contains no numeric measurements for this view.",
                )
            else:
                chart_frame = history.copy()
                chart_frame[field] = values
                x_field = "timestamp" if "timestamp" in chart_frame.columns else "record"
                if x_field == "record":
                    chart_frame[x_field] = range(1, len(chart_frame) + 1)
                chart_frame = chart_frame.dropna(subset=[field])
                st.plotly_chart(
                    make_line_chart(
                        chart_frame,
                        x_field,
                        field,
                        color,
                        y_title=y_title,
                    ),
                    width="stretch",
                    config={"displaylogo": False, "scrollZoom": True},
                )


def _render_condition_panel(data):
    battery = data["battery"]
    prediction = data.get("prediction")
    dataset = data.get("dataset") or {}
    with st.container(border=True, key="voltwise-panel-dashboard-2"):
        render_panel_heading(
            "Battery condition",
            "Current status and model output from the selected source.",
            eyebrow="SYSTEM STATUS",
        )
        condition = battery.get("condition")
        if condition and str(condition).lower() != "not assessed":
            st.markdown(
                f'<div class="condition-value">{escape(str(condition))}</div>',
                unsafe_allow_html=True,
            )
        else:
            render_empty_state(
                "Condition not assessed",
                "No condition classification was supplied by the backend.",
            )

        identity_columns = st.columns(2, gap="small")
        with identity_columns[0]:
            st.markdown('<div class="identity-label">BATTERY ID</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="identity-value">{escape(str(battery.get("battery_id") or "Not supplied"))}</div>',
                unsafe_allow_html=True,
            )
        with identity_columns[1]:
            st.markdown('<div class="identity-label">DATASET</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="identity-value">{escape(str(dataset.get("name") or "Not supplied"))}</div>',
                unsafe_allow_html=True,
            )

        range_km = battery.get("estimated_range_km")
        st.metric(
            "Estimated range",
            f"{range_km:,.1f} km" if range_km is not None else "Unavailable",
            help="Displayed only when supplied by the selected data source.",
        )

        st.markdown('<div class="rail-divider"></div>', unsafe_allow_html=True)
        render_panel_heading("Prediction status", eyebrow="MODEL OUTPUT")
        if prediction:
            status = prediction.get("status", "Result received")
            st.markdown(
                f'<div class="prediction-pill"><span class="source-dot"></span>'
                f'{escape(str(status))}</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                f'Model: {prediction.get("model_name") or "Not identified"}'
            )
            explanation = prediction.get("explanation")
            if explanation:
                st.markdown('<div class="rail-divider"></div>', unsafe_allow_html=True)
                render_panel_heading("Model recommendation", eyebrow="BACKEND EXPLANATION")
                st.write(explanation)
        else:
            render_empty_state(
                "No prediction available",
                "Model-specific recommendations are shown only with an actual backend prediction.",
            )


def _render_recent_events(alerts):
    with st.container(border=True, key="voltwise-panel-dashboard-3"):
        render_panel_heading(
            "Recent battery events",
            "Events and alerts provided by the connected data source.",
            eyebrow="EVENT STREAM",
        )
        if not alerts:
            render_empty_state(
                "No event feed connected",
                "No event records were supplied. This is not an all-clear or safety assessment.",
            )
        else:
            for alert in alerts[:4]:
                severity = str(alert.get("severity", "unclassified")).lower()
                severity_class = (
                    severity if severity in {"critical", "warning", "info"} else "info"
                )
                st.markdown(
                    f'<div class="event-row"><span class="event-severity {severity_class}">'
                    f'{escape(severity.upper())}</span><div class="event-copy">'
                    f'<div class="event-title">{escape(str(alert.get("title") or "Battery event"))}</div>'
                    f'<div class="event-details">{escape(str(alert.get("details") or "Details not supplied"))}</div>'
                    f'</div><div class="event-time">{escape(str(alert.get("timestamp") or ""))}</div></div>',
                    unsafe_allow_html=True,
                )


def render_dashboard():
    try:
        data = load_dashboard_data()
    except BatteryAPIError as error:
        st.error(f"Battery data is unavailable. {error}")
        st.info(
            "No sample values are being substituted. Check the backend service and VOLTWISE_API_URL."
        )
        st.stop()

    battery = data["battery"]
    dataset = data["dataset"]
    prediction = data["prediction"]
    history = data["history"]
    identity = battery.get("battery_id") or dataset.get("cell_id")
    set_battery_context([identity], _latest_record(history))
    rul = prediction.get("rul_cycles") if prediction else None
    is_demo = data["source"] == "demonstration"
    source_note = "Illustrative demo value" if is_demo else "Reported from selected source"
    metrics = [
        (
            "STATE OF CHARGE",
            battery.get("soc_pct"),
            "%",
            source_note,
            battery.get("soc_pct"),
            "battery",
        ),
        (
            "STATE OF HEALTH",
            battery.get("soh_pct"),
            "%",
            source_note,
            battery.get("soh_pct"),
            "health",
        ),
        (
            "REMAINING USEFUL LIFE",
            rul,
            "cycles",
            "Model output only",
            None,
            "life",
        ),
        (
            "BATTERY TEMPERATURE",
            battery.get("temperature_c"),
            "°C",
            source_note,
            None,
            "temperature",
        ),
    ]
    render_page_header(
        "VOLTWISE AI  /  BATTERY INTELLIGENCE",
        "Command Center",
        "A live-ready view of battery health, degradation and operational signals.",
        data["source"],
    )

    for column, (label, value, unit, note, progress, icon) in zip(
        st.columns(4, gap="small"), metrics
    ):
        with column:
            shown_value = _display_value(value) if value is not None else "—"
            footnote = (
                f"Illustrative only · {note}"
                if is_demo and value is not None
                else f"Unavailable · {note}"
                if value is None
                else note
            )
            render_metric_card(
                label,
                shown_value,
                unit,
                footnote,
                progress=progress,
                icon=icon,
            )

    chart_column, rail_column = st.columns([1.8, 1], gap="medium")
    with chart_column:
        with st.container(border=True, key="voltwise-panel-dashboard-4"):
            render_panel_heading(
                "Battery degradation timeline",
                "Historical SOH and backend estimates are visually separated.",
                eyebrow="HEALTH TREND",
            )
            st.plotly_chart(
                make_soh_chart(history, prediction),
                width="stretch",
                config={"displaylogo": False, "scrollZoom": True},
            )
            st.markdown(
                '<div class="chart-legend-note"><span class="legend-mark history-mark"></span>'
                'Observed history <span class="legend-mark prediction-mark"></span>'
                " Model estimate (when supplied)</div>",
                unsafe_allow_html=True,
            )
    with rail_column:
        _render_condition_panel(data)

    first, second, third = st.columns(3, gap="medium")
    with first:
        with st.container(border=True, key="voltwise-panel-dashboard-5"):
            render_panel_heading(
                "Thermal trend",
                "Temperature history from the selected source.",
                eyebrow="THERMAL",
            )
            if "temperature_c" in history:
                st.plotly_chart(
                    make_temperature_chart(history),
                    width="stretch",
                    config={"displaylogo": False, "scrollZoom": True},
                )
            else:
                render_empty_state(
                    "No temperature series",
                    "Temperature readings were not supplied.",
                )
    with second:
        _render_history_chart(
            "Charge / discharge history",
            "Pack current or power where provided.",
            history,
            ("current_a", "power_kw", "energy_kwh"),
            "Current / power",
            COLORS["cyan"],
        )
    with third:
        with st.container(border=True, key="voltwise-panel-dashboard-6"):
            render_panel_heading(
                "Cycle analysis",
                "SOH by recorded cycle count; no cycle count is inferred.",
                eyebrow="LIFECYCLE",
            )
            if {"cycle_count", "soh_pct"}.issubset(history.columns):
                cycle_frame = history.copy()
                cycle_frame["cycle_count"] = pd.to_numeric(
                    cycle_frame["cycle_count"], errors="coerce"
                )
                cycle_frame["soh_pct"] = pd.to_numeric(
                    cycle_frame["soh_pct"], errors="coerce"
                )
                cycle_frame = cycle_frame.dropna(subset=["cycle_count", "soh_pct"])
                if not cycle_frame.empty:
                    st.plotly_chart(
                        make_line_chart(
                            cycle_frame,
                            "cycle_count",
                            "soh_pct",
                            COLORS["teal"],
                            y_title="SOH (%)",
                        ),
                        width="stretch",
                        config={"displaylogo": False, "scrollZoom": True},
                    )
                else:
                    render_empty_state("Cycle analysis unavailable", "No numeric cycle records were supplied.")
            else:
                render_empty_state(
                    "Cycle analysis unavailable",
                    "Cycle count and SOH history are required for this view.",
                )

    _render_recent_events(data.get("alerts", []))
    for warning in data.get("warnings", []):
        st.warning(warning)
