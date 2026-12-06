import pandas as pd
import streamlit as st

from components.charts import COLORS, make_bar_chart
from components.data_access import load_backend_data_or_report
from components.ui import (
    render_empty_state,
    render_page_header,
    render_panel_heading,
)


def _records(section, key):
    value = section.get(key, []) if isinstance(section, dict) else []
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def render_ai_intelligence():
    data = load_backend_data_or_report()
    if data is None:
        return

    prediction = data.get("prediction")
    intelligence = data.get("intelligence") or {}
    render_page_header(
        "VOLTWISE AI  /  MODEL OUTPUTS",
        "AI Intelligence",
        "Model results, anomaly signals and explanations are displayed only when supplied by the backend.",
        data["source"],
    )

    model_columns = st.columns(4)
    model_name = prediction.get("model_name") if prediction else None
    status = prediction.get("status") if prediction else None
    confidence = prediction.get("confidence_pct") if prediction else None
    uncertainty = prediction.get("uncertainty_pct") if prediction else None
    with model_columns[0]:
        st.metric("Model", str(model_name) if model_name else "Not connected")
    with model_columns[1]:
        st.metric("Inference status", str(status) if status else "No output")
    with model_columns[2]:
        st.metric("Confidence", f"{confidence:g}%" if isinstance(confidence, (int, float)) else "Not supplied")
    with model_columns[3]:
        st.metric(
            "Uncertainty",
            f"{uncertainty:g}%" if isinstance(uncertainty, (int, float)) else "Not supplied",
        )

    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True, key="voltwise-panel-ai-intelligence-1"):
            render_panel_heading("Prediction overview", "SOH / RUL values are model outputs, not frontend calculations.")
            if prediction:
                st.write(f'**Generated:** {prediction.get("generated_at", "Timestamp not supplied")}')
                if prediction.get("soh_pct") is not None:
                    st.metric("Predicted SOH", f'{prediction["soh_pct"]:.2f}%')
                if prediction.get("rul_cycles") is not None:
                    st.metric("Predicted RUL", f'{prediction["rul_cycles"]:,.0f} cycles')
                if prediction.get("explanation"):
                    st.write(prediction["explanation"])
            else:
                render_empty_state(
                    "No prediction available",
                    "Connect a model inference endpoint to display predictions here.",
                )
    with right:
        with st.container(border=True, key="voltwise-panel-ai-intelligence-2"):
            render_panel_heading("Anomaly detection & fault classification")
            anomalies = _records(intelligence, "anomalies")
            faults = _records(intelligence, "faults")
            if anomalies:
                st.write("**Backend anomaly records**")
                st.dataframe(pd.DataFrame(anomalies), width="stretch", hide_index=True)
            else:
                render_empty_state("No anomaly output", "No anomaly results were supplied by a connected model.")
            if faults:
                st.write("**Backend fault classifications**")
                st.dataframe(pd.DataFrame(faults), width="stretch", hide_index=True)
            else:
                st.caption("Fault classification output is not available.")

    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True, key="voltwise-panel-ai-intelligence-3"):
            render_panel_heading("Feature importance", "Global explanations returned by the model service.")
            importance = _records(intelligence, "feature_importance")
            if importance and all(
                "feature" in item and isinstance(item.get("importance"), (int, float))
                for item in importance
            ):
                importance_frame = pd.DataFrame(importance).sort_values("importance")
                st.plotly_chart(
                    make_bar_chart(
                        importance_frame.tail(15),
                        "feature",
                        "importance",
                        horizontal=True,
                    ),
                    width="stretch",
                    config={"displaylogo": False},
                )
            else:
                render_empty_state("Feature importance unavailable", "No valid feature-importance values were returned.")

    with right:
        with st.container(border=True, key="voltwise-panel-ai-intelligence-4"):
            render_panel_heading("Individual explanation (SHAP)", "Local explanation values are shown only when supplied.")
            shap_values = _records(intelligence, "shap_values")
            if shap_values and all(
                "feature" in item and isinstance(item.get("shap_value"), (int, float))
                for item in shap_values
            ):
                shap_frame = pd.DataFrame(shap_values).sort_values("shap_value")
                st.plotly_chart(
                    make_bar_chart(
                        shap_frame,
                        "feature",
                        "shap_value",
                        color=COLORS["blue"],
                        horizontal=True,
                    ),
                    width="stretch",
                    config={"displaylogo": False},
                )
            else:
                render_empty_state("SHAP values unavailable", "No individual explanation was supplied by the backend.")

    if data.get("warnings"):
        for warning in data["warnings"]:
            st.warning(warning)
