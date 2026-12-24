"""Page 4 — Demographic Insights: state volume, transaction type, age group, KYC — one takeaway per chart."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from charts import bar_horizontal, donut, bar_vertical
from data_loader import load_filtered_transactions
from filters import render_active_filters, empty_state


def render(filters: dict) -> None:
    render_active_filters(filters)

    txn_df = load_filtered_transactions(
        fund_houses=filters["fund_houses"],
        categories=filters["categories"],
        plans=filters["plans"],
        states=filters["states"],
        age_groups=filters["age_groups"],
        start_date=filters["start_date"],
        end_date=filters["end_date"],
    )

    if txn_df.empty:
        empty_state("No transactions match the current filter selection.")
        return

    txn_df["date"] = pd.to_datetime(txn_df["transaction_date_key"])

    # ---- KPI strip ----
    k1, k2, k3, k4 = st.columns(4)
    total_amt = txn_df["amount_inr"].sum()
    txn_count = len(txn_df)
    unique_investors = txn_df["investor_id"].nunique()
    avg_ticket = total_amt / txn_count if txn_count else 0
    with k1:
        st.metric("Transaction Volume", f"₹{total_amt/1e7:,.1f} Cr",
                  help="Sum of amount_inr across filtered transactions.")
    with k2:
        st.metric("Transaction Count", f"{txn_count:,}",
                  help="Number of filtered transactions.")
    with k3:
        st.metric("Unique Investors", f"{unique_investors:,}",
                  help="Distinct investor_id count.")
    with k4:
        st.metric("Avg Ticket Size", f"₹{avg_ticket:,.0f}",
                  help="Average amount per transaction (₹).")

    st.divider()

    # ---- Row 1: State volume + Transaction type ----
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Transaction Volume by State (Top 10)")
        state_df = (
            txn_df.groupby("state")["amount_inr"]
            .sum()
            .sort_values(ascending=True)
            .tail(10)
            .reset_index()
        )
        if not state_df.empty:
            st.plotly_chart(
                bar_horizontal(
                    state_df,
                    x="amount_inr",
                    y="state",
                    title="Top 10 States — Transaction Volume (₹)",
                    text_format=",.0f",
                ),
                width="stretch",
            )
            st.caption("💡 Takeaway: Maharashtra, Karnataka and Tamil Nadu typically dominate transaction volume — urban tier-1 markets lead SIP adoption.")
        else:
            st.info("No state data available.")

    with col2:
        st.subheader("Transaction Type Mix")
        type_df = txn_df["transaction_type"].value_counts().reset_index()
        type_df.columns = ["transaction_type", "count"]
        if not type_df.empty:
            st.plotly_chart(
                donut(
                    type_df,
                    names="transaction_type",
                    values="count",
                    title="Transaction Type Mix",
                ),
                width="stretch",
            )
            st.caption("💡 Takeaway: SIP transactions indicate recurring, sticky investor behaviour — a higher SIP share points to healthier long-term inflows.")
        else:
            st.info("No transaction type data available.")

    st.divider()

    # ---- Row 2: Age group + KYC status ----
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Investors by Age Group")
        age_order = ["18-25", "26-35", "36-45", "46-55", "56+"]
        age_df = txn_df["age_group"].value_counts().reindex(age_order).fillna(0).reset_index()
        age_df.columns = ["age_group", "count"]
        age_df = age_df[age_df["count"] > 0]
        if not age_df.empty:
            st.plotly_chart(
                bar_vertical(
                    age_df,
                    x="age_group",
                    y="count",
                    title="Transaction Count by Age Group",
                    text_format=",",
                ),
                width="stretch",
            )
            st.caption("💡 Takeaway: The 26-35 and 36-45 groups are typically the largest segments — core earning years drive mutual fund adoption.")
        else:
            st.info("No age group data available.")

    with col4:
        st.subheader("KYC Status")
        kyc_df = txn_df["kyc_status"].value_counts().reset_index()
        kyc_df.columns = ["kyc_status", "count"]
        if not kyc_df.empty:
            st.plotly_chart(
                donut(
                    kyc_df,
                    names="kyc_status",
                    values="count",
                    title="KYC Status Mix",
                ),
                width="stretch",
            )
            st.caption("💡 Takeaway: A high Verified share means onboarding is mature; pending KYC flags represent addressable conversion opportunity.")
        else:
            st.info("No KYC data available.")

    st.divider()

    # ---- Transaction type over time ----
    st.subheader("Transaction Volume Over Time (by Type)")
    txn_df["month"] = txn_df["date"].dt.to_period("M").dt.to_timestamp()
    type_month = (
        txn_df.groupby(["month", "transaction_type"])["amount_inr"]
        .sum()
        .reset_index()
    )
    if not type_month.empty:
        import plotly.express as px
        fig = px.line(
            type_month,
            x="month",
            y="amount_inr",
            color="transaction_type",
            title="Monthly Transaction Volume by Type",
            color_discrete_sequence=["#1D4ED8", "#10B981", "#E11D48"],
        )
        fig.update_layout(
            font=dict(size=11, color="#0B2545"),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            height=320,
            margin=dict(l=60, r=20, t=60, b=50),
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
        )
        fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
        fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False, tickformat=",")
        st.plotly_chart(fig, width="stretch")
