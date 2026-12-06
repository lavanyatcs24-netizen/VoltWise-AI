import math

import pandas as pd
import streamlit as st

from components.charts import make_actual_predicted_chart, make_line_chart, COLORS
from components.data_access import select_observation_source
from components.ui import render_empty_state, render_page_header, render_panel_heading
from services.user_datasets import find_column


def calculate_regression_metrics(actual, predicted):
    pairs = pd.DataFrame({"actual": actual, "predicted": predicted})
    pairs = pairs.apply(pd.to_numeric, errors="coerce").dropna()
    if pairs.empty:
        return pairs, {}
    residuals = pairs["predicted"] - pairs["actual"]
    mae = residuals.abs().mean()
    rmse = math.sqrt((residuals**2).mean())
    denominator = ((pairs["actual"] - pairs["actual"].mean()) ** 2).sum()
    r_squared = (
        1 - (residuals**2).sum() / denominator
        if len(pairs) > 1 and denominator > 0
        else None
    )
    return pairs.assign(residual=residuals), {
        "MAE": float(mae),
        "RMSE": float(rmse),
        "R2": None if r_squared is None else float(r_squared),
        "Samples": int(len(pairs)),
    }


def render_model_evaluation():
    source = select_observation_source("evaluation_source")
    render_page_header(
        "VOLTWISE AI  /  VALIDATION",
        "Model Evaluation",
        "Review measured evaluation metrics only when supplied or computable from uploaded labelled pairs.",
        source["mode"],
    )
    if source["frame"] is None:
        render_empty_state("Evaluation unavailable", "Select an available data source to continue.")
        return

    frame = source["frame"]
    evaluation_data = source["data"].get("evaluation") if source.get("data") else None
    backend_evaluation = evaluation_data if isinstance(evaluation_data, dict) else {}
    regression_metrics = backend_evaluation.get("regression")
    if not isinstance(regression_metrics, dict):
        regression_metrics = None
    actual_column = find_column(frame, "actual_soh")
    predicted_column = find_column(frame, "predicted_soh")
    pairs = pd.DataFrame()
    metrics = {}
    if actual_column is not None and predicted_column is not None:
        pairs, metrics = calculate_regression_metrics(
            frame[actual_column], frame[predicted_column]
        )
    elif regression_metrics:
        metrics = regression_metrics

    with st.container(border=True, key="voltwise-panel-model-evaluation-1"):
        render_panel_heading("Regression metrics", "MAE, RMSE and R² are never estimated by the frontend.")
        metric_names = ("MAE", "RMSE", "R2")
        if metrics and any(name in metrics for name in metric_names):
            columns = st.columns(4)
            for column, name in zip(columns, (*metric_names, "Samples")):
                with column:
                    value = metrics.get(name)
                    st.metric(
                        name,
                        f"{value:.4f}"
                        if isinstance(value, (int, float)) and math.isfinite(value)
                        else "Not supplied",
                    )
            if source["mode"] == "uploaded" and not backend_evaluation:
                st.caption(
                    f"Calculated from {metrics['Samples']} complete rows in the uploaded CSV "
                    "using its actual_soh and predicted_soh columns."
                )
        else:
            render_empty_state(
                "Regression metrics unavailable",
                "Connect backend evaluation results or upload paired actual_soh and predicted_soh columns.",
            )

    actual_predicted = backend_evaluation.get("actual_vs_predicted", [])
    if not isinstance(actual_predicted, list):
        actual_predicted = []
    if not pairs.empty:
        plot_pairs = pairs.rename(
            columns={"actual": "actual_soh", "predicted": "predicted_soh"}
        )
    elif actual_predicted:
        plot_pairs = pd.DataFrame(actual_predicted)
        plot_pairs = plot_pairs.rename(
            columns={"actual": "actual_soh", "predicted": "predicted_soh"}
        )
        if not {"actual_soh", "predicted_soh"}.issubset(plot_pairs.columns):
            plot_pairs = pd.DataFrame()
        else:
            plot_pairs = plot_pairs[["actual_soh", "predicted_soh"]].apply(
                pd.to_numeric, errors="coerce"
            ).dropna()
    else:
        plot_pairs = pd.DataFrame()

    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True, key="voltwise-panel-model-evaluation-2"):
            render_panel_heading("Actual vs predicted", "Validation pairs from the selected source.")
            if not plot_pairs.empty:
                st.plotly_chart(
                    make_actual_predicted_chart(plot_pairs, "actual_soh", "predicted_soh"),
                    width="stretch",
                    config={"displaylogo": False},
                )
            else:
                render_empty_state("No paired evaluation values", "No actual-versus-predicted series was supplied.")

    with right:
        with st.container(border=True, key="voltwise-panel-model-evaluation-3"):
            render_panel_heading("Residual analysis", "Residual = predicted − actual.")
            if not pairs.empty:
                residual_frame = pairs.reset_index(drop=True).reset_index(names="sample")
                st.plotly_chart(
                    make_line_chart(
                        residual_frame,
                        "sample",
                        "residual",
                        COLORS["orange"],
                        y_title="Residual",
                    ),
                    width="stretch",
                    config={"displaylogo": False},
                )
            elif isinstance(backend_evaluation.get("residuals"), list):
                residual_values = pd.to_numeric(
                    pd.Series(backend_evaluation["residuals"]), errors="coerce"
                ).dropna()
                residuals = pd.DataFrame(
                    {"sample": range(len(residual_values)), "residual": residual_values}
                )
                if not residuals.empty:
                    st.plotly_chart(
                        make_line_chart(residuals, "sample", "residual", COLORS["orange"], y_title="Residual"),
                        width="stretch",
                        config={"displaylogo": False},
                    )
                else:
                    render_empty_state("Residuals unavailable", "No numeric residual values were supplied.")
            else:
                render_empty_state("Residuals unavailable", "No residual series was supplied or calculable.")

    with st.container(border=True, key="voltwise-panel-model-evaluation-4"):
        render_panel_heading("Validation and model comparison")
        validation = backend_evaluation.get("validation")
        if isinstance(validation, (dict, list)):
            st.json(validation)
        else:
            render_empty_state("Validation metadata unavailable", "No train/test or battery-wise validation details were supplied.")
        classification = backend_evaluation.get("classification")
        if isinstance(classification, dict) and classification:
            st.write("**Classification metrics returned by backend**")
            st.json(classification)
        model_comparison = backend_evaluation.get("model_comparison", [])
        if isinstance(model_comparison, list):
            comparison_rows = [item for item in model_comparison if isinstance(item, dict)]
            if comparison_rows:
                st.dataframe(pd.DataFrame(comparison_rows), width="stretch", hide_index=True)
