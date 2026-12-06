import pandas as pd
import streamlit as st

from components.charts import COLORS, make_line_chart
from components.data_access import select_observation_source
from components.ui import render_empty_state, render_page_header, render_panel_heading


def _series(frame, field):
    if field not in frame:
        return None
    return pd.to_numeric(frame[field], errors="coerce")


def _render_series_chart(title, caption, frame, field, y_title, color, panel_key):
    with st.container(border=True, key=panel_key):
        render_panel_heading(title, caption)
        values = _series(frame, field)
        if values is None or values.dropna().empty:
            render_empty_state("No compatible column", f"Add a valid {field} column to the selected dataset.")
        else:
            chart_frame = frame.copy()
            chart_frame[field] = values
            x_column = "timestamp" if "timestamp" in chart_frame else None
            if x_column is None:
                chart_frame["record"] = range(1, len(chart_frame) + 1)
                x_column = "record"
            chart_frame = chart_frame.dropna(subset=[field])
            st.plotly_chart(
                make_line_chart(chart_frame, x_column, field, color, y_title=y_title),
                width="stretch",
                config={"displaylogo": False},
            )


def render_battery_analytics():
    source = select_observation_source("analytics_source")
    render_page_header(
        "VOLTWISE AI  /  INSIGHTS",
        "Battery Analytics",
        "Explore charge, health, temperature and cycle trends from the selected source.",
        source["mode"],
    )
    if source["frame"] is None:
        render_empty_state("Analytics unavailable", "Select an available data source to continue.")
        return

    frame = source["frame"].copy()
    data = source["data"]
    if "timestamp" in frame and not frame["timestamp"].dropna().empty:
        valid_dates = frame["timestamp"].dropna()
        start, end = valid_dates.min().date(), valid_dates.max().date()
        selected_dates = st.date_input(
            "Date range",
            value=(start, end),
            min_value=start,
            max_value=end,
            key="analytics_date_range",
        )
        if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
            date_series = frame["timestamp"].dt.date
            frame = frame[date_series.between(selected_dates[0], selected_dates[1])]
    st.caption(f"Selected source: {source['name']} · {source['mode'].replace('_', ' ').title()}")

    summary = st.columns(4)
    for column, field, label, unit in zip(
        summary,
        ("soc_pct", "soh_pct", "rul_cycles", "temperature_c"),
        ("Latest SOC", "Latest SOH", "RUL", "Temperature"),
        ("%", "%", "cycles", "°C"),
    ):
        with column:
            values = _series(frame, field)
            if values is not None and not values.dropna().empty:
                value = values.dropna().iloc[-1]
                st.metric(label, f"{value:,.1f} {unit}")
            elif field == "rul_cycles" and data and data.get("prediction"):
                value = data["prediction"].get("rul_cycles")
                st.metric(label, f"{value:,.0f} {unit}" if value is not None else "Unavailable")
            else:
                st.metric(label, "Unavailable")

    left, right = st.columns(2, gap="medium")
    with left:
        _render_series_chart(
            "State of charge",
            "SOC history from selected data",
            frame,
            "soc_pct",
            "SOC (%)",
            COLORS["blue"],
            "voltwise-panel-analytics-soc",
        )
    with right:
        _render_series_chart(
            "SOH degradation",
            "Historical SOH; model output is shown separately",
            frame,
            "soh_pct",
            "SOH (%)",
            COLORS["green"],
            "voltwise-panel-analytics-soh",
        )

    left, right = st.columns(2, gap="medium")
    with left:
        if "cycle_count" in frame and "soh_pct" in frame:
            cell_frame = frame.copy()
            cell_frame["cycle_count"] = _series(frame, "cycle_count")
            cell_frame["soh_pct"] = _series(frame, "soh_pct")
            cell_frame = cell_frame.dropna(subset=["cycle_count", "soh_pct"])
            with st.container(border=True, key="voltwise-panel-analytics-2"):
                render_panel_heading("Cycle degradation analysis", "Observed SOH by recorded cycle count")
                if not cell_frame.empty:
                    st.plotly_chart(
                        make_line_chart(
                            cell_frame,
                            "cycle_count",
                            "soh_pct",
                            COLORS["teal"] if "teal" in COLORS else COLORS["green"],
                            y_title="SOH (%)",
                        ),
                        width="stretch",
                        config={"displaylogo": False},
                    )
        else:
            _render_series_chart(
                "Battery cycle history",
                "Cycle count when supplied by the selected dataset",
                frame,
                "cycle_count",
                "Cycle count",
                COLORS["orange"],
                "voltwise-panel-analytics-cycle",
            )

    third_left, third_right = st.columns(2, gap="medium")
    with third_left:
        _render_series_chart(
            "RUL history",
            "Remaining useful life is charted only when the selected source includes a series.",
            frame,
            "rul_cycles",
            "RUL (cycles)",
            COLORS["teal"],
            "voltwise-panel-analytics-rul",
        )
    with third_right:
        _render_series_chart(
            "Charge / discharge history",
            "Pack current where supplied; sign convention follows the source dataset",
            frame,
            "current_a",
            "Current (A)",
            COLORS["orange"],
            "voltwise-panel-analytics-current",
        )

    if "cell_id" in frame and "soh_pct" in frame:
        cell_summary = frame.assign(soh_pct=_series(frame, "soh_pct")).dropna(
            subset=["soh_pct", "cell_id"]
        )
        if not cell_summary.empty:
            with st.container(border=True, key="voltwise-panel-analytics-3"):
                render_panel_heading("Cell-level SOH comparison", "Grouped from the selected dataset.")
                grouped = cell_summary.groupby("cell_id", as_index=False)["soh_pct"].mean()
                st.plotly_chart(
                    make_line_chart(grouped, "cell_id", "soh_pct", COLORS["blue"], y_title="Mean SOH (%)"),
                    width="stretch",
                    config={"displaylogo": False},
                )
