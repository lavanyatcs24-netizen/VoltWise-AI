"""Dashboard data provider and Member 4 API integration contract.

Set VOLTWISE_API_URL to the backend base URL to request:
GET /api/v1/dashboard

Expected JSON keys: battery, dataset, history, prediction and optional
alerts/intelligence/thermal/charging/models/evaluation sections. Battery/history
contain reported data; prediction/evaluation fields are backend outputs only.
"""

import math
import os
from datetime import datetime, timedelta

import pandas as pd
import requests


class BatteryAPIError(RuntimeError):
    """Raised when a configured battery API is unavailable or malformed."""


def _make_demo_history(days=45):
    """Return synthetic display-only history; it is not measured telemetry."""
    end = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
    dates = [end - timedelta(days=days - index - 1) for index in range(days)]
    sohs = [
        round(94.2 + (days - index - 1) * 0.018 + math.sin(index * 0.42) * 0.05, 2)
        for index in range(days)
    ]
    sohs[-1] = 94.2
    return pd.DataFrame(
        {
            "timestamp": dates,
            "soh_pct": sohs,
            "temperature_c": [
                round(29.5 + math.sin(index * 0.7) * 2.2 + math.cos(index * 0.18), 1)
                for index in range(days)
            ],
        }
    )


def _demo_payload():
    return {
        "source": "demonstration",
        "battery": {
            "battery_id": "DEMO-CELL-01",
            "soc_pct": 78.4,
            "soh_pct": 94.2,
            "rul_cycles": None,
            "temperature_c": 31.6,
            "estimated_range_km": None,
            "condition": "Not assessed",
        },
        "dataset": {
            "name": "Illustrative sample",
            "cell_id": "DEMO-CELL-01",
            "description": "Synthetic interface data; no research dataset or vehicle feed connected.",
        },
        "history": _make_demo_history(),
        "prediction": None,
        "warnings": [],
        "alerts": [],
        "intelligence": None,
        "thermal": None,
        "charging": None,
        "models": [],
        "evaluation": None,
    }


def _validate_api_payload(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("battery"), dict):
        raise BatteryAPIError("The dashboard response must contain a battery object.")
    if not isinstance(payload.get("history"), list):
        raise BatteryAPIError("The dashboard response must contain a history list.")

    battery = dict(payload["battery"])
    allowed_metrics = {
        "soc_pct": (0, 100),
        "soh_pct": (0, 100),
        "rul_cycles": (0, None),
        "temperature_c": (None, None),
        "estimated_range_km": (0, None),
    }
    for metric, (minimum, maximum) in allowed_metrics.items():
        value = battery.get(metric)
        if value is None:
            continue
        try:
            numeric_value = float(value)
        except (TypeError, ValueError) as error:
            raise BatteryAPIError(f"Battery field '{metric}' must be numeric.") from error
        if not math.isfinite(numeric_value):
            raise BatteryAPIError(f"Battery field '{metric}' must be finite.")
        if minimum is not None and numeric_value < minimum:
            raise BatteryAPIError(f"Battery field '{metric}' is below its valid range.")
        if maximum is not None and numeric_value > maximum:
            raise BatteryAPIError(f"Battery field '{metric}' is above its valid range.")
        battery[metric] = numeric_value

    history = pd.DataFrame(payload["history"])
    required_history_fields = {"timestamp", "soh_pct"}
    if not history.empty and not required_history_fields.issubset(history.columns):
        raise BatteryAPIError("History records must include timestamp and soh_pct.")
    if not history.empty:
        history["timestamp"] = pd.to_datetime(history["timestamp"], errors="coerce")
        if history["timestamp"].isna().any():
            raise BatteryAPIError("History contains an invalid timestamp.")
        for field in ("soh_pct", "temperature_c", "soc_pct"):
            if field in history:
                history[field] = pd.to_numeric(history[field], errors="coerce")
                if history[field].isna().any():
                    raise BatteryAPIError(f"History field '{field}' contains invalid values.")
                if not all(math.isfinite(value) for value in history[field]):
                    raise BatteryAPIError(f"History field '{field}' must contain finite values.")
                if field in ("soh_pct", "soc_pct") and not history[field].between(0, 100).all():
                    raise BatteryAPIError(f"History field '{field}' must be between 0 and 100.")

    prediction = payload.get("prediction")
    if prediction is not None:
        if not isinstance(prediction, dict):
            raise BatteryAPIError("The prediction response must be an object or null.")
        prediction = dict(prediction)
        trajectory = prediction.get("soh_trajectory", [])
        if not isinstance(trajectory, list):
            raise BatteryAPIError("prediction.soh_trajectory must be a list.")
        normalized_trajectory = []
        for point in trajectory:
            if not isinstance(point, dict) or not {"timestamp", "soh_pct"}.issubset(point):
                raise BatteryAPIError(
                    "Each SOH trajectory point must include timestamp and soh_pct."
                )
            point = dict(point)
            point["timestamp"] = pd.to_datetime(point["timestamp"], errors="coerce")
            if pd.isna(point["timestamp"]):
                raise BatteryAPIError("The SOH trajectory contains an invalid timestamp.")
            for field in ("soh_pct", "lower_pct", "upper_pct"):
                if field in point:
                    try:
                        point[field] = float(point[field])
                    except (TypeError, ValueError) as error:
                        raise BatteryAPIError(
                            f"SOH trajectory field '{field}' must be numeric."
                        ) from error
                    if not math.isfinite(point[field]) or not 0 <= point[field] <= 100:
                        raise BatteryAPIError(
                            f"SOH trajectory field '{field}' must be between 0 and 100."
                        )
            if (
                "lower_pct" in point
                and "upper_pct" in point
                and point["lower_pct"] > point["upper_pct"]
            ):
                raise BatteryAPIError("SOH prediction interval bounds are reversed.")
            if ("lower_pct" in point) != ("upper_pct" in point):
                raise BatteryAPIError("SOH prediction intervals must provide both bounds.")
            normalized_trajectory.append(point)
        prediction["soh_trajectory"] = normalized_trajectory
        if prediction.get("rul_cycles") is not None:
            try:
                prediction["rul_cycles"] = float(prediction["rul_cycles"])
            except (TypeError, ValueError) as error:
                raise BatteryAPIError("prediction.rul_cycles must be numeric.") from error
            if not math.isfinite(prediction["rul_cycles"]) or prediction["rul_cycles"] < 0:
                raise BatteryAPIError("prediction.rul_cycles must be a non-negative finite value.")
        knee_point = prediction.get("knee_point")
        if knee_point is not None:
            if not isinstance(knee_point, dict) or "timestamp" not in knee_point:
                raise BatteryAPIError("prediction.knee_point must contain a timestamp.")
            knee_point = dict(knee_point)
            knee_point["timestamp"] = pd.to_datetime(
                knee_point["timestamp"], errors="coerce"
            )
            if pd.isna(knee_point["timestamp"]):
                raise BatteryAPIError("The prediction knee point has an invalid timestamp.")
            if knee_point.get("soh_pct") is not None:
                try:
                    knee_point["soh_pct"] = float(knee_point["soh_pct"])
                except (TypeError, ValueError) as error:
                    raise BatteryAPIError("The knee-point SOH value must be numeric.") from error
                if not math.isfinite(knee_point["soh_pct"]) or not 0 <= knee_point["soh_pct"] <= 100:
                    raise BatteryAPIError("The knee-point SOH value must be between 0 and 100.")
            prediction["knee_point"] = knee_point

    dataset = payload.get("dataset") or {}
    warnings = payload.get("warnings") or []
    if not isinstance(dataset, dict) or not isinstance(warnings, list):
        raise BatteryAPIError("Dataset metadata and warnings have invalid formats.")
    optional_sections = {
        "alerts": (list, []),
        "intelligence": (dict, None),
        "thermal": (dict, None),
        "charging": (dict, None),
        "models": (list, []),
        "evaluation": (dict, None),
    }
    sections = {}
    for key, (expected_type, default) in optional_sections.items():
        section = payload.get(key, default)
        if section is not None and not isinstance(section, expected_type):
            raise BatteryAPIError(f"Dashboard field '{key}' has an invalid format.")
        if key in ("alerts", "models") and section:
            if any(not isinstance(item, dict) for item in section):
                raise BatteryAPIError(f"Dashboard field '{key}' entries must be objects.")
        sections[key] = section
    return {
        "source": "api",
        "battery": battery,
        "dataset": dataset,
        "history": history,
        "prediction": prediction,
        "warnings": [str(item) for item in warnings],
        **sections,
    }


def load_dashboard_data():
    """Load live backend data when configured; never mask API failures with demo data."""
    api_url = os.getenv("VOLTWISE_API_URL", "").strip().rstrip("/")
    if not api_url:
        return _demo_payload()

    try:
        response = requests.get(
            f"{api_url}/api/v1/dashboard",
            timeout=(3.05, 8),
        )
        response.raise_for_status()
        payload = response.json()
    except requests.exceptions.JSONDecodeError as error:
        raise BatteryAPIError("The configured battery API returned invalid JSON.") from error
    except requests.RequestException as error:
        raise BatteryAPIError(
            "Could not reach the configured battery API. Verify service availability and network access."
        ) from error
    except ValueError as error:
        raise BatteryAPIError("The configured battery API returned invalid JSON.") from error
    return _validate_api_payload(payload)
