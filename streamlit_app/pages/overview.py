"""Page 1 — Overview: KPI cards, SIP trend, category mix, top AMCs."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from charts import kpi_card, bar_horizontal, line_chart, line_actual_vs_forecast
from data_loader import (
    load_aum_history,
    load_monthly_sip,
    load_category_inflows,
    load_filtered_funds,
    load_industry_folios,
)
from filters import render_active_filters, empty_state
from metrics import total_aum, latest_sip_inflow, sip_yoy_growth, total_folios, scheme_count


def render(filters: dict) -> None:
    render_active_filters(filters)

    # ---- Load data (filtered) ----
    aum_df = load_aum_history()
    sip_df = load_monthly_sip()
    cat_df = load_category_inflows()
    folio_df = load_industry_folios()
    funds_df = load_filtered_funds(
        fund_houses=filters["fund_houses"],
        categories=filters["categories"],
        plans=filters["plans"],
    )

    if funds_df.empty:
        empty_state("No schemes match the current AMC / category / plan selection.")
        return

    # ---- KPI Row ----
    total_aum_val = total_aum(aum_df)
    sip_val = latest_sip_inflow(sip_df)
    yoy_val = sip_yoy_growth(sip_df)
    folios_val = total_folios(folio_df)
    schemes_val = scheme_count(funds_df)

    kpi_cols = st.columns(5)
    with kpi_cols[0]:
        kpi_card(
            "Total AUM",
            f"₹{total_aum_val/1e5:,.1f} L Cr",
            "All fund houses · latest date",
            help_text="Sum of aum_crore from fact_aum at the most recent date_key.",
        )
    with kpi_cols[1]:
        kpi_card(
            "Monthly SIP Inflow",
            f"₹{sip_val:,.0f} Cr",
            "Latest month",
            help_text="sip_inflow_crore from the last row of monthly_sip_inflows.",
        )
    with kpi_cols[2]:
        kpi_card(
            "SIP YoY Growth",
            f"{yoy_val:.1f}%",
            "Year over year",
            delta=f"{yoy_val:.1f}%",
            help_text="yoy_growth_pct from the last row of monthly_sip_inflows.",
        )
    with kpi_cols[3]:
        kpi_card(
            "Total Folios",
            f"{folios_val:.1f} Cr",
            "Investor accounts",
            help_text="total_folios_crore from the last row of industry_folio_count.",
        )
    with kpi_cols[4]:
        kpi_card(
            "Schemes Tracked",
            f"{schemes_val}",
            "After AMC / category / plan filter",
            help_text="Distinct amfi_code count in the filtered fund master.",
        )

    st.divider()

    # ---- Chart row 1: SIP trend + Category mix ----
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("SIP Inflow Trend")
        recent_sip = sip_df.tail(12)
        st.plotly_chart(
            line_chart(
                recent_sip,
                x="month",
                y="sip_inflow_crore",
                title="Monthly SIP Inflow (Last 12 Months)",
                y_tickformat=",",
            ),
            width="stretch",
        )
    with chart_col2:
        st.subheader("Category Mix — Net Inflows (Latest Month)")
        latest_month = cat_df["month"].max()
        cat_latest = cat_df[cat_df["month"] == latest_month].sort_values(
            "net_inflow_crore", ascending=True
        )
        if not cat_latest.empty:
            st.plotly_chart(
                bar_horizontal(
                    cat_latest,
                    x="net_inflow_crore",
                    y="category",
                    title=f"Category Net Inflows — {pd.to_datetime(latest_month).strftime('%b %Y')}",
                    text_format=",.0f",
                ),
                width="stretch",
            )
        else:
            st.info("No category inflow data available.")

    # ---- Chart row 2: Top AMCs by AUM + Folios trend ----
    chart_col3, chart_col4 = st.columns(2)
    with chart_col3:
        st.subheader("Top AMCs by AUM")
        latest_aum_date = aum_df["date_key"].max()
        aum_latest = aum_df[aum_df["date_key"] == latest_aum_date].sort_values(
            "aum_crore", ascending=True
        ).tail(10)
        if not aum_latest.empty:
            st.plotly_chart(
                bar_horizontal(
                    aum_latest,
                    x="aum_crore",
                    y="fund_house",
                    title=f"Top 10 Fund Houses by AUM ({pd.to_datetime(latest_aum_date).strftime('%b %Y')})",
                    text_format=",",
                ),
                width="stretch",
            )
        else:
            st.info("No AUM data available.")
    with chart_col4:
        st.subheader("Investor Folios Trend")
        st.plotly_chart(
            line_chart(
                folio_df.tail(12),
                x="month",
                y="total_folios_crore",
                title="Total Investor Folios (Last 12 Months)",
                y_tickformat=".1f",
            ),
            width="stretch",
        )

    # ---- Full-width: SIP actual vs forecast ----
    st.subheader("SIP Inflow — Actual vs 6-Month Forecast")
    sip_dates = pd.to_datetime(sip_df["month"])
    recent_df = sip_df.tail(10).copy()
    recent_df["month"] = sip_dates.tail(10).values
    last_month = sip_dates.iloc[-1]
    forecast_months = pd.date_range(
        start=last_month + pd.Timedelta(days=30), periods=6, freq="MS"
    )
    recent_growth = sip_df["sip_inflow_crore"].pct_change().dropna().tail(6).mean()
    forecast_values = []
    val = sip_df["sip_inflow_crore"].iloc[-1]
    for _ in range(6):
        val = val * (1 + recent_growth)
        forecast_values.append(val)
    forecast_df = pd.DataFrame({"month": forecast_months, "sip_inflow_crore": forecast_values})
    st.plotly_chart(
        line_actual_vs_forecast(
            recent_df, "month", "sip_inflow_crore",
            forecast_df, "SIP Inflow — Actual vs Forecast", height=300,
        ),
        width="stretch",
    )
