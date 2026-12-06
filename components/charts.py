import pandas as pd
import plotly.graph_objects as go


COLORS = {
    "green": "#36d399",
    "teal": "#2dd4bf",
    "cyan": "#48c9f5",
    "navy": "#17304a",
    "blue": "#63a9ff",
    "orange": "#f5b860",
    "grid": "#26394e",
    "text": "#a9bacb",
}


def _base_figure(height=280):
    figure = go.Figure()
    figure.update_layout(
        margin={"l": 12, "r": 12, "t": 24, "b": 12},
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, Segoe UI, sans-serif", "color": COLORS["text"], "size": 11},
        hovermode="x unified",
        legend={
            "orientation": "h",
            "y": 1.15,
            "x": 0,
            "font": {"size": 10, "color": "#c5d0dc"},
        },
    )
    figure.update_xaxes(showgrid=False, linecolor=COLORS["grid"], tickformat="%b %d")
    figure.update_yaxes(showgrid=True, gridcolor=COLORS["grid"], zeroline=False, automargin=True)
    return figure


def make_line_chart(frame, x, y, color=None, title=None, y_title=None, fill=False):
    figure = _base_figure()
    if frame.empty or x not in frame or y not in frame:
        return figure
    color = color or COLORS["green"]
    figure.add_trace(
        go.Scatter(
            x=frame[x],
            y=frame[y],
            mode="lines",
            name=y,
            line={"color": color, "width": 2.4, "shape": "spline"},
            fill="tozeroy" if fill else None,
            fillcolor="rgba(41,213,176,0.10)" if fill else None,
            hovertemplate="%{x}<br>%{y:.3g}<extra></extra>",
        )
    )
    if title:
        figure.update_layout(title={"text": title, "font": {"size": 14, "color": "#edf3f8"}})
    figure.update_yaxes(title=y_title)
    return figure


def make_bar_chart(frame, x, y, color=None, horizontal=False, y_title=None):
    figure = _base_figure(height=max(240, min(440, 26 * len(frame) + 100)))
    if frame.empty or x not in frame or y not in frame:
        return figure
    figure.add_trace(
        go.Bar(
            x=frame[y] if horizontal else frame[x],
            y=frame[x] if horizontal else frame[y],
            orientation="h" if horizontal else "v",
            marker_color=color or COLORS["teal"],
            hovertemplate="%{y}: %{x:.3g}<extra></extra>" if horizontal else "%{x}: %{y:.3g}<extra></extra>",
        )
    )
    figure.update_layout(showlegend=False)
    figure.update_xaxes(title=y_title if horizontal else None)
    return figure


def make_histogram_chart(values, name, color=None):
    figure = _base_figure(height=260)
    figure.add_trace(
        go.Histogram(
            x=values,
            name=name,
            marker_color=color or COLORS["blue"],
            opacity=0.86,
            hovertemplate="%{x:.2f}<br>Count %{y}<extra></extra>",
        )
    )
    figure.update_layout(showlegend=False, bargap=0.08)
    figure.update_xaxes(title=name)
    figure.update_yaxes(title="Count")
    return figure


def make_actual_predicted_chart(frame, actual_column, predicted_column):
    figure = _base_figure(height=300)
    if frame.empty:
        return figure
    figure.add_trace(
        go.Scatter(
            x=frame[actual_column],
            y=frame[predicted_column],
            mode="markers",
            name="Evaluation pairs",
            marker={"color": COLORS["teal"], "size": 7, "opacity": 0.8},
            hovertemplate="Actual %{x:.3f}<br>Predicted %{y:.3f}<extra></extra>",
        )
    )
    minimum = min(frame[actual_column].min(), frame[predicted_column].min())
    maximum = max(frame[actual_column].max(), frame[predicted_column].max())
    figure.add_trace(
        go.Scatter(
            x=[minimum, maximum],
            y=[minimum, maximum],
            mode="lines",
            name="Perfect agreement",
            line={"color": COLORS["orange"], "dash": "dash"},
        )
    )
    figure.update_xaxes(title="Actual SOH")
    figure.update_yaxes(title="Predicted SOH")
    return figure


def make_soh_chart(history, prediction=None):
    """Plot observed SOH and optional backend-provided estimates and intervals."""
    figure = _base_figure(height=310)
    if not history.empty and {"timestamp", "soh_pct"}.issubset(history.columns):
        figure.add_trace(
            go.Scatter(
                x=history["timestamp"],
                y=history["soh_pct"],
                mode="lines+markers",
                name="Historical SOH",
                line={"color": COLORS["blue"], "width": 2.8},
                marker={"size": 4, "color": COLORS["blue"]},
                hovertemplate="%{x|%b %d, %Y}<br>SOH %{y:.2f}%<extra></extra>",
            )
        )

    trajectory = prediction.get("soh_trajectory", []) if prediction else []
    if trajectory:
        trajectory_frame = pd.DataFrame(trajectory)
        if {"timestamp", "soh_pct"}.issubset(trajectory_frame.columns):
            if {"lower_pct", "upper_pct"}.issubset(trajectory_frame.columns):
                figure.add_trace(
                    go.Scatter(
                        x=trajectory_frame["timestamp"],
                        y=trajectory_frame["lower_pct"],
                        mode="lines",
                        line={"width": 0},
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )
                figure.add_trace(
                    go.Scatter(
                        x=trajectory_frame["timestamp"],
                        y=trajectory_frame["upper_pct"],
                        mode="lines",
                        line={"width": 0},
                        fill="tonexty",
                        fillcolor="rgba(41,213,176,0.15)",
                        name="Prediction interval",
                        hoverinfo="skip",
                    )
                )
            figure.add_trace(
                go.Scatter(
                    x=trajectory_frame["timestamp"],
                    y=trajectory_frame["soh_pct"],
                    mode="lines+markers",
                    name="Backend estimate",
                    line={"color": COLORS["teal"], "width": 2.4, "dash": "dash"},
                    marker={"size": 4},
                    hovertemplate="%{x|%b %d, %Y}<br>Estimated SOH %{y:.2f}%<extra></extra>",
                )
            )

    knee_point = prediction.get("knee_point") if prediction else None
    if knee_point and knee_point.get("timestamp") is not None:
        figure.add_vline(
            x=knee_point["timestamp"],
            line={"color": COLORS["orange"], "dash": "dot", "width": 1.5},
        )
        if knee_point.get("soh_pct") is not None:
            figure.add_trace(
                go.Scatter(
                    x=[knee_point["timestamp"]],
                    y=[knee_point["soh_pct"]],
                    mode="markers",
                    name="Backend knee point",
                    marker={"color": COLORS["orange"], "size": 10, "symbol": "diamond"},
                )
            )
    figure.update_yaxes(title="State of health (%)", range=[0, 105])
    return figure


def make_temperature_chart(history):
    figure = _base_figure(height=260)
    if not history.empty and {"timestamp", "temperature_c"}.issubset(history.columns):
        figure.add_trace(
            go.Scatter(
                x=history["timestamp"],
                y=history["temperature_c"],
                mode="lines",
                name="Temperature",
                line={"color": COLORS["blue"], "width": 2.2},
                hovertemplate="%{x|%b %d, %Y}<br>%{y:.1f} °C<extra></extra>",
            )
        )
    figure.update_yaxes(title="Temperature (°C)")
    return figure


def make_cell_heatmap(cell_ids, values, metric_name):
    figure = go.Figure(
        data=go.Heatmap(
            z=[[value] for value in values],
            x=[metric_name],
            y=[str(cell) for cell in cell_ids],
            colorscale=[[0, "#355c9a"], [0.5, "#29d5b0"], [1, "#f0b45e"]],
            colorbar={"title": metric_name},
            hovertemplate="%{y}<br>%{x}: %{z:.2f}<extra></extra>",
        )
    )
    figure.update_layout(
        height=max(220, min(500, len(cell_ids) * 28 + 80)),
        margin={"l": 8, "r": 8, "t": 12, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, Segoe UI, sans-serif", "color": COLORS["text"], "size": 10},
    )
    return figure
