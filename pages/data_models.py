import pandas as pd
import streamlit as st

from components.data_access import load_backend_data_or_report
from components.ui import render_empty_state, render_page_header, render_panel_heading
from services.user_datasets import (
    NAME_KEY,
    FRAME_KEY,
    UserDatasetError,
    data_quality_summary,
    find_column,
    read_uploaded_csv,
    store_uploaded_dataset,
)


def render_data_models():
    backend = load_backend_data_or_report()
    render_page_header(
        "VOLTWISE AI  /  DATA GOVERNANCE",
        "Data & Models",
        "Inspect user-provided CSVs and backend registry metadata with clear provenance.",
        backend["source"] if backend else "unavailable",
    )

    with st.container(border=True, key="voltwise-panel-data-models-1"):
        render_panel_heading("Dataset intake", "CSV files remain in this Streamlit session; no server-side training is performed.")
        upload = st.file_uploader(
            "Upload a battery dataset",
            type=["csv"],
            key="voltwise_csv_upload",
            help="Upload one CSV file. A successful upload becomes available to analytics pages in this session.",
        )
        if upload is not None:
            try:
                frame = read_uploaded_csv(upload)
            except UserDatasetError as error:
                st.error(str(error))
                st.session_state.pop(FRAME_KEY, None)
                st.session_state.pop(NAME_KEY, None)
            else:
                store_uploaded_dataset(upload.name, frame)

        stored = st.session_state.get(FRAME_KEY)
        filename = st.session_state.get(NAME_KEY)
        if stored is None:
            render_empty_state("No user dataset uploaded", "Upload a CSV to inspect its schema and basic data quality.")
        else:
            summary = data_quality_summary(stored)
            metric_columns = st.columns(4)
            for column, label, value in zip(
                metric_columns,
                ("Rows", "Columns", "Duplicate rows", "Missing cells"),
                (
                    summary["rows"],
                    summary["columns"],
                    summary["duplicate_rows"],
                    summary["missing_cells"],
                ),
            ):
                with column:
                    st.metric(label, value)
            st.caption(f"Uploaded file: {filename} · user-provided CSV · not verified telemetry")
            st.dataframe(
                stored.head(30).astype("string"),
                width="stretch",
                hide_index=True,
            )

            missing_rows = [
                {"Column": column, "Missing values": count}
                for column, count in summary["missing_by_column"].items()
            ]
            if missing_rows:
                st.write("**Missing-value summary**")
                st.dataframe(missing_rows, width="stretch", hide_index=True)
            else:
                st.info("No missing cells were found by the basic CSV scan. This does not validate scientific suitability.")
            if summary["invalid_by_column"]:
                st.warning("Some recognized numeric columns contain non-numeric entries.")
                st.dataframe(
                    [
                        {"Column": column, "Invalid numeric entries": count}
                        for column, count in summary["invalid_by_column"].items()
                    ],
                    width="stretch",
                    hide_index=True,
                )

            recognized = [
                logical
                for logical in (
                    "timestamp",
                    "soc_pct",
                    "soh_pct",
                    "rul_cycles",
                    "temperature_c",
                    "cycle_count",
                    "cell_id",
                    "actual_soh",
                    "predicted_soh",
                )
                if find_column(stored, logical) is not None
            ]
            st.write("**Recognized fields:** " + (", ".join(recognized) if recognized else "None of the standard battery fields"))
            csv_bytes = stored.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download current CSV",
                data=csv_bytes,
                file_name=filename or "uploaded_dataset.csv",
                mime="text/csv",
                key="download_uploaded_csv",
            )

    with st.container(border=True, key="voltwise-panel-data-models-2"):
        render_panel_heading("Backend model registry", "Model status is listed only when returned by the connected backend.")
        models = backend.get("models", []) if backend else []
        if models:
            st.dataframe(pd.DataFrame(models), width="stretch", hide_index=True)
        else:
            render_empty_state("Registry unavailable", "No model registry records were supplied. No model status is fabricated.")
        if backend and backend.get("dataset"):
            st.write("**Backend dataset metadata**")
            st.json(backend["dataset"])
