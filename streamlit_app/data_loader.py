"""Read-only data access layer for the Bluestock MF Analytics Streamlit app.

All access goes through parameterised SQLite queries against ``bluestock_mf.db``.
No secrets, no writes — the connection is read-only by design.

Public functions are cached with :func:`streamlit.cache_data` so slicer changes
stay fast. Heavy joins and aggregations are pre-computed once per filter slice.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Paths (relative to repo root)
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = REPO_ROOT / "bluestock_mf.db"


@st.cache_resource
def _get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Open a read-only SQLite connection (cached for the session)."""
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@st.cache_data(show_spinner=False)
def _query(sql: str, params: tuple[Any, ...] = (), db_path: Path = DB_PATH) -> pd.DataFrame:
    """Execute a read-only parameterised query and return a DataFrame."""
    conn = _get_connection(db_path)
    df = pd.read_sql_query(sql, conn, params=params)
    return df


# ---------------------------------------------------------------------------
# Dimension / master data
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_fund_master() -> pd.DataFrame:
    """All schemes with metadata (AMC, category, plan, benchmark, expense, risk)."""
    sql = """
    SELECT amfi_code, fund_house, scheme_name, category, sub_category, plan,
           launch_date, benchmark, expense_ratio_pct, exit_load_pct,
           min_sip_amount, min_lumpsum_amount, fund_manager, risk_category,
           sebi_category_code
    FROM dim_fund
    """
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_performance() -> pd.DataFrame:
    """Scheme-level performance metrics (1yr/3yr/5yr returns, Sharpe, Sortino, etc.)."""
    sql = """
    SELECT amfi_code, scheme_name, fund_house, category, plan,
           return_1yr_pct, return_3yr_pct, return_5yr_pct,
           benchmark_3yr_pct, alpha, beta, sharpe_ratio, sortino_ratio,
           std_dev_ann_pct, max_drawdown_pct, aum_crore, expense_ratio_pct,
           morningstar_rating, risk_grade
    FROM fact_performance
    """
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_nav_history() -> pd.DataFrame:
    """Daily NAV history for every scheme (amfi_code, date_key, nav)."""
    sql = "SELECT amfi_code, date_key, nav FROM fact_nav ORDER BY date_key"
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_transactions() -> pd.DataFrame:
    """Investor transactions (investor, date, scheme, type, amount, state, demographics)."""
    sql = """
    SELECT investor_id, transaction_date_key, amfi_code, transaction_type,
           amount_inr, state, city, city_tier, age_group, gender,
           annual_income_lakh, payment_mode, kyc_status
    FROM fact_transactions
    """
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_aum_history() -> pd.DataFrame:
    """AUM by fund house over time."""
    sql = "SELECT date_key, fund_house, aum_crore, num_schemes FROM fact_aum ORDER BY date_key"
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_portfolio_holdings() -> pd.DataFrame:
    """Portfolio holdings (scheme -> stock -> sector -> weight)."""
    sql = """
    SELECT amfi_code, stock_symbol, stock_name, sector, weight_pct,
           market_value_cr, current_price_inr, portfolio_date
    FROM portfolio_holdings
    """
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_benchmark_indices() -> pd.DataFrame:
    """Benchmark index daily close values (NIFTY 50, NIFTY 100, etc.)."""
    sql = "SELECT date, index_name, close_value FROM benchmark_indices ORDER BY date"
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_monthly_sip() -> pd.DataFrame:
    """Monthly SIP inflows time series."""
    sql = "SELECT month, sip_inflow_crore, active_sip_accounts_crore, new_sip_accounts_lakh, sip_aum_lakh_crore, yoy_growth_pct FROM monthly_sip_inflows ORDER BY month"
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_category_inflows() -> pd.DataFrame:
    """Monthly net inflows by category."""
    sql = "SELECT month, category, net_inflow_crore FROM category_inflows ORDER BY month"
    return _query(sql)


@st.cache_data(show_spinner=False)
def load_industry_folios() -> pd.DataFrame:
    """Industry folio counts by type over time."""
    sql = "SELECT month, total_folios_crore, equity_folios_crore, debt_folios_crore, hybrid_folios_crore, others_folios_crore FROM industry_folio_count ORDER BY month"
    return _query(sql)


# ---------------------------------------------------------------------------
# Dimension helpers
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def list_fund_houses() -> list[str]:
    """Distinct fund houses (AMCs), sorted."""
    df = load_fund_master()
    return sorted(df["fund_house"].dropna().unique().tolist())


@st.cache_data(show_spinner=False)
def list_categories() -> list[str]:
    """Distinct categories, sorted."""
    df = load_fund_master()
    return sorted(df["category"].dropna().unique().tolist())


@st.cache_data(show_spinner=False)
def list_plans() -> list[str]:
    """Distinct plans (Regular / Direct), sorted."""
    df = load_fund_master()
    return sorted(df["plan"].dropna().unique().tolist())


@st.cache_data(show_spinner=False)
def list_states() -> list[str]:
    """Distinct investor states, sorted."""
    df = load_transactions()
    return sorted(df["state"].dropna().unique().tolist())


@st.cache_data(show_spinner=False)
def list_age_groups() -> list[str]:
    """Distinct age groups, sorted."""
    df = load_transactions()
    return sorted(df["age_group"].dropna().unique().tolist())


@st.cache_data(show_spinner=False)
def date_range_nav() -> tuple[str, str]:
    """Min and max NAV dates as ISO strings."""
    df = load_nav_history()
    dates = pd.to_datetime(df["date_key"])
    return dates.min().date().isoformat(), dates.max().date().isoformat()


# ---------------------------------------------------------------------------
# Filtered views (parameterised by slicer selections)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_filtered_funds(
    fund_houses: tuple[str, ...] | None = None,
    categories: tuple[str, ...] | None = None,
    plans: tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """Return schemes matching the active AMC / category / plan slicers."""
    df = load_fund_master()
    if fund_houses:
        df = df[df["fund_house"].isin(fund_houses)]
    if categories:
        df = df[df["category"].isin(categories)]
    if plans:
        df = df[df["plan"].isin(plans)]
    return df


@st.cache_data(show_spinner=False)
def load_filtered_nav(
    amfi_codes: tuple[int, ...] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """NAV history optionally filtered by scheme codes and date range."""
    df = load_nav_history()
    df["date"] = pd.to_datetime(df["date_key"])
    if amfi_codes:
        df = df[df["amfi_code"].isin(amfi_codes)]
    if start_date:
        df = df[df["date"] >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df["date"] <= pd.to_datetime(end_date)]
    return df.sort_values("date")


@st.cache_data(show_spinner=False)
def load_filtered_transactions(
    fund_houses: tuple[str, ...] | None = None,
    categories: tuple[str, ...] | None = None,
    plans: tuple[str, ...] | None = None,
    states: tuple[str, ...] | None = None,
    age_groups: tuple[str, ...] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Transactions joined to fund metadata, filtered by all active slicers."""
    txn = load_transactions()
    funds = load_fund_master()

    # Join scheme -> fund metadata so we can filter by AMC / category / plan
    df = txn.merge(funds[["amfi_code", "fund_house", "category", "plan"]], on="amfi_code", how="left")
    df["date"] = pd.to_datetime(df["transaction_date_key"])

    if fund_houses:
        df = df[df["fund_house"].isin(fund_houses)]
    if categories:
        df = df[df["category"].isin(categories)]
    if plans:
        df = df[df["plan"].isin(plans)]
    if states:
        df = df[df["state"].isin(states)]
    if age_groups:
        df = df[df["age_group"].isin(age_groups)]
    if start_date:
        df = df[df["date"] >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df["date"] <= pd.to_datetime(end_date)]

    return df.sort_values("date")


@st.cache_data(show_spinner=False)
def load_filtered_performance(
    fund_houses: tuple[str, ...] | None = None,
    categories: tuple[str, ...] | None = None,
    plans: tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """Performance metrics joined to fund metadata, filtered by slicers."""
    df = load_performance()
    # load_performance already carries fund_house / category / plan — no join needed.
    if fund_houses:
        df = df[df["fund_house"].isin(fund_houses)]
    if categories:
        df = df[df["category"].isin(categories)]
    if plans:
        df = df[df["plan"].isin(plans)]
    return df


@st.cache_data(show_spinner=False)
def load_filtered_portfolio(
    amfi_codes: tuple[int, ...] | None = None,
) -> pd.DataFrame:
    """Portfolio holdings optionally filtered by scheme codes."""
    df = load_portfolio_holdings()
    if amfi_codes:
        df = df[df["amfi_code"].isin(amfi_codes)]
    return df


@st.cache_data(show_spinner=False)
def load_filtered_benchmark(
    index_names: tuple[str, ...] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Benchmark index values optionally filtered by index and date range."""
    df = load_benchmark_indices()
    df["date"] = pd.to_datetime(df["date"])
    if index_names:
        df = df[df["index_name"].isin(index_names)]
    if start_date:
        df = df[df["date"] >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df["date"] <= pd.to_datetime(end_date)]
    return df.sort_values("date")
