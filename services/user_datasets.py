"""Session-scoped user CSV upload helpers."""

import pandas as pd
import streamlit as st


FRAME_KEY = "voltwise_uploaded_frame"
NAME_KEY = "voltwise_uploaded_name"

COLUMN_ALIASES = {
    "timestamp": ("timestamp", "datetime", "date", "time", "cycle_date"),
    "soc_pct": ("soc_pct", "soc", "state_of_charge", "state of charge"),
    "soh_pct": ("soh_pct", "soh", "state_of_health", "state of health"),
    "rul_cycles": ("rul_cycles", "rul", "remaining_useful_life"),
    "temperature_c": ("temperature_c", "temperature", "temp_c", "temp", "cell_temperature"),
    "cycle_count": ("cycle_count", "cycle", "cycles", "cycle_number"),
    "cell_id": ("cell_id", "cell", "battery_id", "battery"),
    "current_a": ("current_a", "current", "current_amp"),
    "voltage_v": ("voltage_v", "voltage", "voltage_volts"),
    "actual_soh": ("actual_soh", "soh_actual", "actual", "y_true"),
    "predicted_soh": ("predicted_soh", "soh_predicted", "predicted", "y_pred"),
}


class UserDatasetError(ValueError):
    """Raised when an uploaded CSV cannot be read as a dataset."""


def read_uploaded_csv(upload):
    try:
        frame = pd.read_csv(upload)
    except (UnicodeDecodeError, pd.errors.ParserError, OSError, ValueError) as error:
        raise UserDatasetError(f"Could not read the CSV file: {error}") from error
    if frame.empty or len(frame.columns) == 0:
        raise UserDatasetError("The uploaded CSV is empty.")
    frame.columns = [str(column).strip() for column in frame.columns]
    return frame


def store_uploaded_dataset(name, frame):
    st.session_state[FRAME_KEY] = frame
    st.session_state[NAME_KEY] = name


def get_uploaded_dataset():
    frame = st.session_state.get(FRAME_KEY)
    if frame is None:
        return None
    return st.session_state.get(NAME_KEY, "uploaded.csv"), frame


def find_column(frame, canonical_name):
    aliases = {
        alias.lower().replace(" ", "_") for alias in COLUMN_ALIASES[canonical_name]
    }
    for column in frame.columns:
        normalized = (
            str(column).strip().lower().replace(" ", "_").replace("-", "_")
        )
        if normalized in aliases:
            return column
    return None


def normalize_history(frame):
    """Map recognized CSV columns for visualizations without inferring data."""
    result = pd.DataFrame(index=frame.index)
    for canonical_name in COLUMN_ALIASES:
        column = find_column(frame, canonical_name)
        if column is not None:
            result[canonical_name] = frame[column]
    if "timestamp" in result:
        result["timestamp"] = pd.to_datetime(result["timestamp"], errors="coerce")
    return result.reset_index(drop=True)


def data_quality_summary(frame):
    missing = frame.isna().sum()
    invalid_by_column = {}
    numeric_fields = (
        "soc_pct",
        "soh_pct",
        "rul_cycles",
        "temperature_c",
        "cycle_count",
        "current_a",
        "voltage_v",
        "actual_soh",
        "predicted_soh",
    )
    for field in numeric_fields:
        column = find_column(frame, field)
        if column is not None:
            numeric_values = pd.to_numeric(frame[column], errors="coerce")
            invalid_count = int((frame[column].notna() & numeric_values.isna()).sum())
            if invalid_count:
                invalid_by_column[column] = invalid_count
    return {
        "rows": len(frame),
        "columns": len(frame.columns),
        "duplicate_rows": int(frame.duplicated().sum()),
        "missing_cells": int(missing.sum()),
        "missing_by_column": missing[missing > 0].to_dict(),
        "invalid_by_column": invalid_by_column,
    }
