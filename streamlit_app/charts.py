"""Shared Plotly chart builders for the Bluestock MF Analytics Streamlit app.

Every chart uses the registered Bluestock Plotly template and brand palette so
the app reads as one consistent design system. All hover tooltips include the
entity name, metric with units, and the period.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go

from theme import (
    NAVY, ROYAL_BLUE, EMERALD, SLATE, ROSE, CARD_BG,
    CATEGORICAL,
)


def _base_layout(title: str, height: int = 360, **kwargs) -> go.Layout:
    """Common layout overrides applied to every chart."""
    return go.Layout(
        title=dict(text=title, x=0.02, xanchor="left",
                   font=dict(size=15, color=NAVY)),
        height=height,
        margin=dict(l=60, r=20, t=60, b=50),
        font=dict(size=11, color=NAVY),
        plot_bgcolor=CARD_BG,
        paper_bgcolor=CARD_BG,
        **kwargs,
    )


def kpi_card(
    title: str,
    value: str,
    subtitle: str = "",
    help_text: str = "",
    delta: str | None = None,
) -> None:
    """Render a single KPI card with optional delta and help tooltip.

    Uses Streamlit native components (metric + caption) so it works inside
    columns and responds to theme.
    """
    import streamlit as st

    delta_color = "normal" if (delta is None or not delta.startswith("-")) else "inverse"
    st.metric(
        label=title,
        value=value,
        delta=delta,
        delta_color=delta_color,
        help=help_text or subtitle,
    )
    if help_text:
        st.caption(f"💡 {help_text}")


def bar_horizontal(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str = ROYAL_BLUE,
    text_format: str | None = None,
    height: int = 360,
    hover_extra: dict[str, Any] | None = None,
) -> go.Figure:
    """Horizontal bar chart with value labels and custom hover."""
    plot_df = df.sort_values(x, ascending=True)
    text = None
    if text_format:
        text = plot_df[x].map(lambda v: f"{v:{text_format}}")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=plot_df[x],
        y=plot_df[y],
        orientation="h",
        marker=dict(color=color, line=dict(width=0)),
        text=text,
        textposition="outside",
        textfont=dict(size=10, color=NAVY),
        hovertemplate=(
            "<b>%{y}</b><br>"
            + f"{x}: " + ("%{x:" + text_format + "}" if text_format else "%{x}")
            + "<extra></extra>"
        ),
        cliponaxis=False,
    ))
    fig.update_layout(_base_layout(title, height=height))
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
    fig.update_yaxes(autorange="reversed", categoryorder="total ascending",
                     showgrid=False, zeroline=False)
    return fig


def bar_vertical(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str = ROYAL_BLUE,
    text_format: str | None = None,
    height: int = 360,
) -> go.Figure:
    """Vertical bar chart with value labels."""
    plot_df = df.sort_values(y, ascending=False)
    text = None
    if text_format:
        text = plot_df[y].map(lambda v: f"{v:{text_format}}")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=plot_df[x],
        y=plot_df[y],
        marker=dict(color=color, line=dict(width=0)),
        text=text,
        textposition="outside",
        textfont=dict(size=10, color=NAVY),
        hovertemplate=(
            "<b>%{x}</b><br>"
            + f"{y}: " + ("%{y:" + text_format + "}" if text_format else "%{y}")
            + "<extra></extra>"
        ),
        cliponaxis=False,
    ))
    fig.update_layout(_base_layout(title, height=height))
    fig.update_xaxes(showgrid=False, zeroline=False, tickangle=0)
    fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
    return fig


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str = ROYAL_BLUE,
    height: int = 300,
    y_tickformat: str | None = None,
    hover_y_prefix: str = "",
) -> go.Figure:
    """Line chart with markers."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df[x],
        y=df[y],
        mode="lines+markers",
        line=dict(color=color, width=3),
        marker=dict(size=6, color=color, line=dict(width=1, color="white")),
        name=title,
        hovertemplate=(
            "<b>%{x}</b><br>"
            + f"{hover_y_prefix}{y}: " + ("%{y:" + y_tickformat + "}" if y_tickformat else "%{y}")
            + "<extra></extra>"
        ),
    ))
    fig.update_layout(_base_layout(title, height=height))
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False,
                     tickformat=y_tickformat)
    return fig


def line_actual_vs_forecast(
    df_actual: pd.DataFrame,
    x: str,
    y: str,
    df_forecast: pd.DataFrame,
    title: str,
    height: int = 300,
) -> go.Figure:
    """Actual (solid) vs forecast (dashed) line chart."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_actual[x], y=df_actual[y],
        mode="lines+markers",
        line=dict(color=NAVY, width=3),
        marker=dict(size=5),
        name="Actual",
        hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df_forecast[x], y=df_forecast[y],
        mode="lines+markers",
        line=dict(color=ROSE, width=3, dash="dash"),
        marker=dict(size=5, symbol="diamond"),
        name="Forecast",
        hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr (forecast)<extra></extra>",
    ))
    fig.update_layout(
        _base_layout(title, height=height),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=10)),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False, tickformat="%b %y")
    fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False, tickformat=",")
    return fig


def donut(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str,
    height: int = 300,
    color_seq: list[str] | None = None,
) -> go.Figure:
    """Donut chart with label + percent."""
    color_seq = color_seq or CATEGORICAL
    fig = go.Figure(go.Pie(
        labels=df[names],
        values=df[values],
        hole=0.55,
        marker=dict(colors=color_seq, line=dict(color="white", width=2)),
        textinfo="label+percent",
        textfont=dict(size=10),
        hovertemplate="<b>%{label}</b><br>%{value:,} (%{percent})<extra></extra>",
        sort=False,
    ))
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=15, color=NAVY)),
        font=dict(size=11, color=NAVY),
        height=height,
        margin=dict(l=20, r=20, t=50, b=20),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5,
                    font=dict(size=10)),
        plot_bgcolor=CARD_BG,
        paper_bgcolor=CARD_BG,
    )
    return fig


def scatter_risk_return(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    size_col: str | None = None,
    color_col: str | None = None,
    height: int = 420,
) -> go.Figure:
    """Risk-return scatter (bubble chart) with custom hover."""
    size = None
    if size_col and size_col in df.columns:
        max_val = df[size_col].max() or 1
        size = (df[size_col] / max_val) * 25 + 8

    color = None
    colorscale = "Viridis"
    colorbar = None
    if color_col and color_col in df.columns:
        color = df[color_col]
        colorbar = dict(title=color_col)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df[x],
        y=df[y],
        mode="markers",
        marker=dict(
            size=size,
            color=color,
            colorscale=colorscale,
            showscale=color is not None,
            colorbar=colorbar,
            line=dict(width=1, color="white"),
            opacity=0.85,
        ),
        customdata=df[["scheme_name", "fund_house"]].values if {"scheme_name", "fund_house"}.issubset(df.columns) else None,
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Fund House: %{customdata[1]}<br>"
            + f"{y}: %{{y:.2f}}<br>"
            + f"{x}: %{{x:.2f}}<extra></extra>"
        ) if {"scheme_name", "fund_house"}.issubset(df.columns) else None,
    ))
    fig.add_hline(y=0, line_dash="dash", line_color=SLATE, line_width=1)
    fig.add_vline(x=0, line_dash="dash", line_color=SLATE, line_width=1)
    fig.update_layout(
        _base_layout(title, height=height),
        xaxis_title=x,
        yaxis_title=y,
    )
    return fig


def sunburst_sector_stock(
    df: pd.DataFrame,
    title: str,
    height: int = 420,
) -> go.Figure:
    """Two-level sunburst: sector -> stock symbol."""
    unique_sectors = df["sector"].unique()
    labels, parents, values = [], [], []
    for sec in unique_sectors:
        sec_df = df[df["sector"] == sec]
        sec_wt = float(sec_df["weight_pct"].sum())
        labels.append(sec)
        parents.append("")
        values.append(sec_wt)
        for _, row in sec_df.iterrows():
            labels.append(row["stock_symbol"])
            parents.append(sec)
            values.append(float(row["weight_pct"]))

    fig = go.Figure(go.Sunburst(
        labels=labels,
        parents=parents,
        values=values,
        branchvalues="total",
        marker=dict(colors=CATEGORICAL, line=dict(color="white", width=1)),
        hovertemplate="<b>%{label}</b><br>Weight: %{value:.1f}%<extra></extra>",
        maxdepth=2,
    ))
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=15, color=NAVY)),
        font=dict(size=11, color=NAVY),
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        plot_bgcolor=CARD_BG,
        paper_bgcolor=CARD_BG,
    )
    return fig


def nav_history_line(
    df: pd.DataFrame,
    scheme_name: str,
    benchmark_df: pd.DataFrame | None = None,
    benchmark_name: str | None = None,
    title: str = "NAV History",
) -> go.Figure:
    """NAV history line with optional benchmark overlay (normalised)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["nav"],
        mode="lines",
        line=dict(color=ROYAL_BLUE, width=2),
        name=scheme_name,
        hovertemplate="<b>%{x|%d %b %Y}</b><br>NAV: %{y:.4f}<extra></extra>",
    ))
    if benchmark_df is not None and not benchmark_df.empty and benchmark_name:
        # Normalise benchmark to start at same NAV for overlay comparison
        bm = benchmark_df.sort_values("date")
        bm_norm = bm["close_value"] / bm["close_value"].iloc[0] * df["nav"].iloc[0]
        fig.add_trace(go.Scatter(
            x=bm["date"], y=bm_norm,
            mode="lines",
            line=dict(color=SLATE, width=2, dash="dash"),
            name=benchmark_name,
            hovertemplate="<b>%{x|%d %b %Y}</b><br>Benchmark (norm.): %{y:.4f}<extra></extra>",
        ))
    fig.update_layout(
        _base_layout(title, height=400),
        xaxis_title="Date",
        yaxis_title="NAV (₹)",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
    return fig


def rolling_returns_bar(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    height: int = 300,
) -> go.Figure:
    """Rolling returns bar chart — green for positive, rose for negative."""
    colors = [EMERALD if v >= 0 else ROSE for v in df[y]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df[x],
        y=df[y],
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="<b>%{x}</b><br>Return: %{y:.2f}%<extra></extra>",
        cliponaxis=False,
    ))
    fig.update_layout(_base_layout(title, height=height))
    fig.update_xaxes(showgrid=False, zeroline=False, tickangle=0)
    fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=True,
                     zerolinecolor=SLATE, tickformat=".1f")
    return fig
