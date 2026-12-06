from html import escape

import streamlit as st


MODE_COPY = {
    "demonstration": (
        "DEMO DATA",
        "Illustrative interface values only; not live telemetry or ML output.",
    ),
    "api": (
        "BACKEND CONNECTED",
        "Values and predictions are shown only as supplied by the backend.",
    ),
    "uploaded": (
        "UPLOADED DATA",
        "User-provided data; not verified as live vehicle telemetry.",
    ),
    "simulation": (
        "SIMULATION",
        "Scenario outputs are calculations from assumptions entered below.",
    ),
    "unavailable": (
        "DATA UNAVAILABLE",
        "No backend or supported dataset is currently available.",
    ),
}

METRIC_ICONS = {
    "battery": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="17" height="10" rx="2"/><path d="M22 10v4M7 10v4m4-4v4m4-4v4"/></svg>',
    "health": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-8-4.5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 6.5-8 11-8 11Z"/><path d="M8 12h2l1.2-2.3L13 15l1.2-3H16"/></svg>',
    "life": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h10M7 21h10M8 3c0 4 4 5 4 9s-4 5-4 9m8-18c0 4-4 5-4 9s4 5 4 9"/></svg>',
    "temperature": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 14.8V5a3 3 0 0 0-6 0v9.8a5 5 0 1 0 6 0Z"/><path d="M11 8v9"/></svg>',
}


def set_battery_context(options, last_updated=None):
    cleaned_options = []
    for option in options:
        value = str(option).strip() if option is not None else ""
        if value and value not in cleaned_options:
            cleaned_options.append(value)
    if not cleaned_options:
        cleaned_options = ["Battery ID unavailable"]

    st.session_state["voltwise_battery_options"] = cleaned_options
    selected = st.session_state.get("voltwise_battery_selector")
    if selected not in cleaned_options:
        st.session_state["voltwise_battery_selector"] = cleaned_options[0]
    st.session_state["voltwise_last_updated"] = (
        str(last_updated) if last_updated else None
    )


def render_page_header(kicker, title, subtitle, data_mode):
    mode_key = data_mode if data_mode in MODE_COPY else "unavailable"
    mode_label, mode_description = MODE_COPY[mode_key]
    battery_options = st.session_state.get(
        "voltwise_battery_options", ["Battery ID unavailable"]
    )
    selected = st.session_state.get("voltwise_battery_selector")
    if selected not in battery_options:
        st.session_state["voltwise_battery_selector"] = battery_options[0]

    title_column, control_column = st.columns([1.62, 1], gap="medium")
    with title_column:
        st.markdown(
            f'<div class="page-heading"><div class="page-kicker">'
            f'{escape(kicker)}</div><h1 class="page-title">{escape(title)}</h1>'
            f'<div class="page-subtitle">{escape(subtitle)}</div></div>',
            unsafe_allow_html=True,
        )
    with control_column:
        battery_column, status_column = st.columns([1.12, 1], gap="small")
        with battery_column:
            st.markdown('<div class="control-label">BATTERY</div>', unsafe_allow_html=True)
            st.selectbox(
                "Battery selection",
                options=battery_options,
                key="voltwise_battery_selector",
                label_visibility="collapsed",
                disabled=len(battery_options) < 2,
            )
        with status_column:
            st.markdown(
                f'<div class="source-label">DATA MODE</div>'
                f'<div class="source-badge source-{mode_key}">'
                f'<span class="source-dot"></span>{escape(mode_label)}</div>',
                unsafe_allow_html=True,
            )
            updated = st.session_state.get("voltwise_last_updated")
            st.markdown(
                f'<div class="last-updated">LATEST RECORD<br>'
                f'<strong>{escape(updated or "Not supplied")}</strong></div>',
                unsafe_allow_html=True,
            )
    st.markdown(
        f'<div class="source-description">{escape(mode_description)}</div>',
        unsafe_allow_html=True,
    )


def render_empty_state(title, details):
    st.markdown(
        f'<div class="empty-state"><div class="empty-title">{escape(str(title))}</div>'
        f'<div class="empty-description">{escape(str(details))}</div></div>',
        unsafe_allow_html=True,
    )


def render_panel_heading(title, caption=None, eyebrow=None):
    eyebrow_html = (
        f'<div class="panel-eyebrow">{escape(str(eyebrow))}</div>' if eyebrow else ""
    )
    caption_html = (
        f'<div class="section-caption">{escape(str(caption))}</div>' if caption else ""
    )
    st.markdown(
        f'<div class="section-heading-wrap">{eyebrow_html}'
        f'<div class="section-heading">{escape(str(title))}</div>{caption_html}</div>',
        unsafe_allow_html=True,
    )


def render_metric_card(label, value, unit, footnote, progress=None, icon="battery"):
    icon_svg = METRIC_ICONS.get(icon, METRIC_ICONS["battery"])
    progress_html = ""
    if progress is not None:
        progress_value = max(0.0, min(100.0, float(progress)))
        progress_html = (
            '<div class="metric-progress"><span '
            f'style="width:{progress_value:.1f}%"></span></div>'
        )
    st.markdown(
        f'<div class="metric-card"><div class="metric-card-top">'
        f'<div class="metric-label">{escape(str(label))}</div>'
        f'<span class="metric-icon">{icon_svg}</span></div>'
        f'<div class="metric-value">{escape(str(value))}'
        f'<span class="metric-unit">{escape(str(unit))}</span></div>'
        f'<div class="metric-foot">{escape(str(footnote))}</div>'
        f'{progress_html}</div>',
        unsafe_allow_html=True,
    )
