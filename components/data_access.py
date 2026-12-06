import streamlit as st

from components.ui import set_battery_context
from services.battery_data import BatteryAPIError, load_dashboard_data
from services.user_datasets import get_uploaded_dataset, normalize_history


def _latest_timestamp(frame):
    if "timestamp" not in frame or frame["timestamp"].dropna().empty:
        return None
    latest = frame["timestamp"].dropna().max()
    return latest.strftime("%b %d, %Y %H:%M")


def _set_context(data, frame, uploaded=False):
    if uploaded:
        options = (
            frame["cell_id"].dropna().astype(str).unique().tolist()
            if "cell_id" in frame
            else []
        )
    else:
        battery = data.get("battery") or {}
        dataset = data.get("dataset") or {}
        identity = battery.get("battery_id") or dataset.get("cell_id")
        options = [identity] if identity else []
    set_battery_context(options, _latest_timestamp(frame))


def _filter_selected_battery(frame):
    if "cell_id" not in frame:
        return frame
    selected = st.session_state.get("voltwise_battery_selector")
    cell_ids = frame["cell_id"].astype(str)
    if selected in cell_ids.values:
        return frame.loc[cell_ids == selected].reset_index(drop=True)
    return frame


def load_backend_data_or_report():
    try:
        data = load_dashboard_data()
    except BatteryAPIError as error:
        set_battery_context([])
        st.error(f"Backend data is unavailable. {error}")
        st.info("No demo values were substituted for this failed API request.")
        return None
    _set_context(data, data["history"])
    return data


def select_observation_source(key):
    uploaded = get_uploaded_dataset()
    options = ["Backend / demonstration data"]
    if uploaded is not None:
        options.append(f"Uploaded CSV · {uploaded[0]}")

    choice = st.selectbox("Data source", options, key=key)
    if uploaded is not None and choice == options[-1]:
        frame = normalize_history(uploaded[1])
        _set_context(None, frame, uploaded=True)
        return {
            "mode": "uploaded",
            "name": uploaded[0],
            "frame": _filter_selected_battery(frame),
            "data": None,
        }

    try:
        data = load_dashboard_data()
    except BatteryAPIError as error:
        set_battery_context([])
        st.error(f"Backend data is unavailable. {error}")
        st.info(
            "Select an uploaded CSV, or reconnect the backend. No demo fallback was applied."
        )
        return {"mode": "unavailable", "name": None, "frame": None, "data": None}

    frame = data["history"].copy()
    _set_context(data, frame)
    return {
        "mode": data["source"],
        "name": data["dataset"].get("name", data["source"]),
        "frame": frame,
        "data": data,
    }
