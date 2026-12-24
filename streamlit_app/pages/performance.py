"""Page 2 — Performance vs Nifty: returns, excess return, risk-return scatter, ranked table."""

from __future__ import annotations

import streamlit as st

from charts import scatter_risk_return
from data_loader import load_filtered_performance
from filters import render_active_filters, empty_state
from metrics import fund_vs_benchmark_excess, top_funds_by_return


def render(filters: dict) -> None:
    render_active_filters(filters)

    perf_df = load_filtered_performance(
        fund_houses=filters["fund_houses"],
        categories=filters["categories"],
        plans=filters["plans"],
    )

    if perf_df.empty:
        empty_state("No funds match the current AMC / category / plan selection.")
        return

    st.subheader("Returns by Horizon (1yr / 3yr / 5yr)")
    ret_col1, ret_col2, ret_col3 = st.columns(3)
    with ret_col1:
        avg_1yr = perf_df["return_1yr_pct"].mean()
        st.metric("Avg 1-Year Return", f"{avg_1yr:.2f}%",
                  help="Mean of return_1yr_pct across filtered funds.")
    with ret_col2:
        avg_3yr = perf_df["return_3yr_pct"].mean()
        st.metric("Avg 3-Year Return", f"{avg_3yr:.2f}%",
                  help="Mean of return_3yr_pct across filtered funds.")
    with ret_col3:
        avg_5yr = perf_df["return_5yr_pct"].mean()
        st.metric("Avg 5-Year Return", f"{avg_5yr:.2f}%",
                  help="Mean of return_5yr_pct across filtered funds.")

    st.divider()

    # ---- Fund vs benchmark excess return ----
    st.subheader("Fund vs Benchmark — Excess Return (3-Year)")
    excess_df = fund_vs_benchmark_excess(perf_df, horizon="3yr")
    if not excess_df.empty:
        excess_plot = excess_df[["scheme_name", "excess_return_pct"]].copy()
        excess_plot = excess_plot.sort_values("excess_return_pct", ascending=True).tail(10)
        # Colour: emerald for outperformance, rose for underperformance
        colours = [
            "#10B981" if v >= 0 else "#E11D48" for v in excess_plot["excess_return_pct"]
        ]
        fig = _bar_with_colours(
            excess_plot, "excess_return_pct", "scheme_name",
            "Top 10 Funds — 3-Year Excess Return vs Benchmark (pp)",
            colours,
        )
        st.plotly_chart(fig, width="stretch")

        st.caption(
            "Excess return = fund 3yr return − benchmark 3yr return (percentage points). "
            "Emerald = outperformance, rose = underperformance. Never red and green side by side."
        )
    else:
        st.info("Benchmark data not available for excess return calculation.")

    st.divider()

    # ---- Risk-return scatter ----
    st.subheader("Risk–Return Scatter — Sharpe vs Sortino")
    scatter_df = perf_df[["scheme_name", "fund_house", "category", "sharpe_ratio",
                          "sortino_ratio", "aum_crore", "return_3yr_pct"]].copy()
    st.plotly_chart(
        scatter_risk_return(
            scatter_df,
            x="sortino_ratio",
            y="sharpe_ratio",
            title="Sharpe vs Sortino — bubble size = AUM, colour = 3yr return",
            size_col="aum_crore",
            color_col="return_3yr_pct",
        ),
        width="stretch",
    )

    st.divider()

    # ---- Ranked fund table ----
    st.subheader("Ranked Fund Table — Top 15 by 3-Year Return")
    top_df = top_funds_by_return(perf_df, horizon="3yr", n=15)
    display_cols = ["scheme_name", "fund_house", "category", "plan",
                    "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
                    "sharpe_ratio", "sortino_ratio", "aum_crore", "expense_ratio_pct"]
    display_df = top_df[display_cols].copy()
    display_df.columns = ["Scheme", "Fund House", "Category", "Plan",
                          "1yr %", "3yr %", "5yr %", "Sharpe", "Sortino", "AUM (₹ Cr)", "Expense %"]
    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        column_config={
            "AUM (₹ Cr)": st.column_config.NumberColumn(format="%,.0f"),
            "Expense %": st.column_config.NumberColumn(format="%.2f"),
            "1yr %": st.column_config.NumberColumn(format="%.2f"),
            "3yr %": st.column_config.NumberColumn(format="%.2f"),
            "5yr %": st.column_config.NumberColumn(format="%.2f"),
            "Sharpe": st.column_config.NumberColumn(format="%.2f"),
            "Sortino": st.column_config.NumberColumn(format="%.2f"),
        },
    )


def _bar_with_colours(df, x, y, title, colours):
    """Horizontal bar with per-bar colours (used for excess return)."""
    import plotly.graph_objects as go
    from charts import _base_layout
    from theme import NAVY

    plot_df = df.sort_values(x, ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=plot_df[x],
        y=plot_df[y],
        orientation="h",
        marker=dict(color=colours, line=dict(width=0)),
        text=plot_df[x].map(lambda v: f"{v:+.2f}"),
        textposition="outside",
        textfont=dict(size=10, color=NAVY),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Excess return: %{x:+.2f} pp<extra></extra>"
        ),
        cliponaxis=False,
    ))
    fig.update_layout(_base_layout(title, height=400))
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=True,
                     zerolinecolor="#64748B", tickformat="+.2f")
    fig.update_yaxes(autorange="reversed", categoryorder="total ascending",
                     showgrid=False, zeroline=False)
    return fig
