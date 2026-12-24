"""Page 3 — Fund Detail (drill-through target): NAV history, rolling returns, benchmark overlay, metadata."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from charts import nav_history_line, rolling_returns_bar
from data_loader import (
    load_fund_master,
    load_filtered_nav,
    load_filtered_benchmark,
    load_filtered_portfolio,
)
from filters import render_active_filters, empty_state


def render(filters: dict, selected_fund_amfi: int | None = None) -> None:
    render_active_filters(filters)

    funds = load_fund_master()

    # ---- Fund selector (drill-through target) ----
    if selected_fund_amfi is not None and selected_fund_amfi in funds["amfi_code"].values:
        fund_row = funds[funds["amfi_code"] == selected_fund_amfi].iloc[0]
    else:
        # Default to first fund matching filters, else first overall
        filtered = funds.copy()
        if filters["fund_houses"]:
            filtered = filtered[filtered["fund_house"].isin(filters["fund_houses"])]
        if filters["categories"]:
            filtered = filtered[filtered["category"].isin(filters["categories"])]
        if filters["plans"]:
            filtered = filtered[filtered["plan"].isin(filters["plans"])]
        if filtered.empty:
            empty_state("No funds match the current filter selection.")
            return
        fund_row = filtered.iloc[0]

    amfi_code = int(fund_row["amfi_code"])
    scheme_name = fund_row["scheme_name"]

    # ---- Breadcrumb / back ----
    st.markdown(
        f"""
        <div style="font-size:0.85rem;color:#64748B;margin-bottom:0.5rem;">
          🏠 <b>Overview</b> &gt; <b>Performance vs Nifty</b> &gt;
          <span style="color:#0B2545;">Fund Detail: {scheme_name}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("← Back to Performance vs Nifty", key="btn_back_fund_detail"):
        st.session_state["page"] = "Performance vs Nifty"
        st.session_state["selected_fund_amfi"] = None
        st.rerun()

    st.subheader(f"Fund Detail — {scheme_name}")
    st.caption(f"AMFI Code: {amfi_code}  ·  {fund_row['fund_house']}  ·  {fund_row['category']}  ·  {fund_row['plan']} Plan")

    # ---- Metadata card ----
    meta_col1, meta_col2, meta_col3, meta_col4 = st.columns(4)
    with meta_col1:
        st.metric("Benchmark", fund_row["benchmark"] or "—",
                  help="Scheme benchmark index.")
    with meta_col2:
        st.metric("Expense Ratio", f"{fund_row['expense_ratio_pct']:.2f}%",
                  help="Annual expense ratio (% of AUM).")
    with meta_col3:
        st.metric("Risk Category", fund_row["risk_category"] or "—",
                  help="SEBI risk category.")
    with meta_col4:
        launch = pd.to_datetime(fund_row["launch_date"]).strftime("%d %b %Y") if pd.notna(fund_row["launch_date"]) else "—"
        st.metric("Launch Date", launch, help="Scheme launch date.")

    st.divider()

    # ---- NAV History + Benchmark overlay ----
    nav_col, bench_col = st.columns([3, 1])
    with nav_col:
        st.subheader("NAV History")
        nav_df = load_filtered_nav(
            amfi_codes=(amfi_code,),
            start_date=filters["start_date"],
            end_date=filters["end_date"],
        )
        if not nav_df.empty:
            # Benchmark overlay: use the fund's benchmark index
            bm_name = fund_row["benchmark"]
            bm_df = load_filtered_benchmark(
                index_names=(bm_name,) if bm_name else None,
                start_date=filters["start_date"],
                end_date=filters["end_date"],
            ) if bm_name else pd.DataFrame()
            st.plotly_chart(
                nav_history_line(nav_df, scheme_name, bm_df, bm_name),
                width="stretch",
            )
        else:
            st.info("No NAV data for the selected date range.")

    with bench_col:
        st.subheader("Fund Snapshot")
        perf_row = _get_perf_row(amfi_code)
        if perf_row is not None:
            st.metric("3-Year Return", f"{perf_row['return_3yr_pct']:.2f}%",
                      help="3-year annualised return (%).")
            st.metric("Sharpe Ratio", f"{perf_row['sharpe_ratio']:.2f}",
                      help="Risk-adjusted return (Sharpe).")
            st.metric("Sortino Ratio", f"{perf_row['sortino_ratio']:.2f}",
                      help="Downside-risk-adjusted return (Sortino).")
            st.metric("Max Drawdown", f"{perf_row['max_drawdown_pct']:.2f}%",
                      help="Maximum drawdown (%).")
            st.metric("AUM", f"₹{perf_row['aum_crore']:,.0f} Cr",
                      help="Assets under management (₹ Crore).")

    st.divider()

    # ---- Rolling returns ----
    st.subheader("Rolling Returns (1-Year, Annualised)")
    if not nav_df.empty:
        rolling = _compute_rolling_returns(nav_df, window_days=252)
        if not rolling.empty:
            st.plotly_chart(
                rolling_returns_bar(
                    rolling,
                    x="period_end",
                    y="rolling_return_pct",
                    title=f"1-Year Rolling Returns — {scheme_name}",
                ),
                width="stretch",
            )
        else:
            st.info("Insufficient NAV history for rolling returns.")
    else:
        st.info("No NAV data for rolling returns.")

    st.divider()

    # ---- Portfolio holdings (drill-down) ----
    st.subheader("Portfolio Holdings (Top 10 by Weight)")
    port_df = load_filtered_portfolio(amfi_codes=(amfi_code,))
    if not port_df.empty:
        port_latest = port_df.sort_values("weight_pct", ascending=False).head(10)
        import plotly.graph_objects as go
        from charts import _base_layout
        from theme import NAVY
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=port_latest["weight_pct"],
            y=port_latest["stock_name"].str.split(" Ltd").str[0] + " (" + port_latest["stock_symbol"] + ")",
            orientation="h",
            marker=dict(color=NAVY, line=dict(width=0)),
            text=port_latest["weight_pct"].map(lambda v: f"{v:.1f}%"),
            textposition="outside",
            textfont=dict(size=10, color=NAVY),
            hovertemplate="<b>%{y}</b><br>Weight: %{x:.1f}%<extra></extra>",
            cliponaxis=False,
        ))
        fig.update_layout(_base_layout("Top 10 Holdings by Weight", height=320))
        fig.update_xaxes(title="Weight (%)", tickformat=".1f")
        fig.update_yaxes(autorange="reversed", categoryorder="total ascending")
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No portfolio holdings data for this scheme.")


def _get_perf_row(amfi_code: int):
    """Fetch the performance row for a scheme (lazy import to avoid circular deps)."""
    from data_loader import load_performance
    perf = load_performance()
    row = perf[perf["amfi_code"] == amfi_code]
    return row.iloc[0] if not row.empty else None


def _compute_rolling_returns(nav_df: pd.DataFrame, window_days: int = 252) -> pd.DataFrame:
    """Compute rolling window returns from daily NAV."""
    df = nav_df.sort_values("date").copy()
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["nav"])
    if len(df) < window_days:
        return pd.DataFrame()
    df["rolling_return_pct"] = (
        df["nav"].pct_change(periods=window_days) * 100
    )
    out = df[["date", "rolling_return_pct"]].dropna().copy()
    out.columns = ["period_end", "rolling_return_pct"]
    return out.tail(24)  # last ~2 years of rolling points
