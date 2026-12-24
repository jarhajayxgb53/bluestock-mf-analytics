"""Pytest suite for shared metric definitions (reconciliation with metrics CSVs)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import pytest

from metrics import (
    total_aum,
    latest_sip_inflow,
    sip_yoy_growth,
    total_folios,
    scheme_count,
    fund_vs_benchmark_excess,
    top_funds_by_return,
    assert_kpis_match,
    reconcile_kpis,
)


# ---------------------------------------------------------------------------
# Fixtures: tiny in-memory frames that mirror the real schema
# ---------------------------------------------------------------------------
@pytest.fixture
def aum_df():
    return pd.DataFrame(
        {
            "date_key": ["2025-12-31", "2025-12-31", "2025-11-30", "2025-11-30"],
            "fund_house": ["AMC A", "AMC B", "AMC A", "AMC B"],
            "aum_crore": [100000, 80000, 95000, 78000],
        }
    )


@pytest.fixture
def sip_df():
    return pd.DataFrame(
        {
            "month": pd.date_range("2025-10-01", periods=3, freq="MS"),
            "sip_inflow_crore": [30000, 31000, 32000],
            "yoy_growth_pct": [None, None, 15.5],
        }
    )


@pytest.fixture
def folios_df():
    return pd.DataFrame(
        {
            "month": pd.date_range("2025-10-01", periods=3, freq="MS"),
            "total_folios_crore": [25.0, 25.5, 26.0],
        }
    )


@pytest.fixture
def fund_df():
    return pd.DataFrame(
        {
            "amfi_code": [1, 2, 3],
            "scheme_name": ["Fund A", "Fund B", "Fund C"],
        }
    )


@pytest.fixture
def perf_df():
    return pd.DataFrame(
        {
            "amfi_code": [1, 2, 3],
            "scheme_name": ["Fund A", "Fund B", "Fund C"],
            "fund_house": ["AMC A", "AMC B", "AMC A"],
            "category": ["Large Cap", "Mid Cap", "Large Cap"],
            "plan": ["Regular", "Direct", "Regular"],
            "return_1yr_pct": [10.0, 12.0, 11.0],
            "return_3yr_pct": [12.0, 14.0, 13.0],
            "return_5yr_pct": [14.0, 16.0, 15.0],
            "benchmark_3yr_pct": [11.0, 13.0, 12.0],
            "sharpe_ratio": [0.8, 0.9, 0.85],
            "sortino_ratio": [1.0, 1.1, 1.05],
            "aum_crore": [100000, 80000, 90000],
        }
    )


# ---------------------------------------------------------------------------
# KPI metric tests
# ---------------------------------------------------------------------------
def test_total_aum(latest_date_df=None):
    df = pd.DataFrame(
        {
            "date_key": ["2025-12-31", "2025-12-31", "2025-11-30"],
            "aum_crore": [100000, 80000, 90000],
        }
    )
    assert total_aum(df) == 180000.0


def test_latest_sip_inflow(sip_df):
    assert latest_sip_inflow(sip_df) == 32000.0


def test_sip_yoy_growth(sip_df):
    assert sip_yoy_growth(sip_df) == 15.5


def test_total_folios(folios_df):
    assert total_folios(folios_df) == 26.0


def test_scheme_count(fund_df):
    assert scheme_count(fund_df) == 3


# ---------------------------------------------------------------------------
# Performance metric tests
# ---------------------------------------------------------------------------
def test_fund_vs_benchmark_excess(perf_df):
    result = fund_vs_benchmark_excess(perf_df, horizon="3yr")
    assert "excess_return_pct" in result.columns
    # Fund A: 12.0 - 11.0 = 1.0
    assert result.loc[result["amfi_code"] == 1, "excess_return_pct"].iloc[0] == 1.0


def test_top_funds_by_return(perf_df):
    result = top_funds_by_return(perf_df, horizon="3yr", n=2)
    assert len(result) == 2
    # Fund B (14.0) then Fund C (13.0)
    assert result.iloc[0]["scheme_name"] == "Fund B"
    assert result.iloc[1]["scheme_name"] == "Fund C"


# ---------------------------------------------------------------------------
# Reconciliation tests
# ---------------------------------------------------------------------------
def test_reconcile_kpis_structure(aum_df, sip_df, folios_df, fund_df):
    result = reconcile_kpis(aum_df, sip_df, folios_df, fund_df)
    assert "total_aum_crore" in result
    assert "scheme_count" in result
    assert "app" in result["scheme_count"]


def test_assert_kpis_match_no_mismatch():
    rec = {
        "m1": {"app": 100, "csv": 100, "match": True},
        "m2": {"app": 50, "csv": 50, "match": True},
    }
    assert assert_kpis_match(rec) == []


def test_assert_kpis_match_flags_mismatch():
    rec = {
        "m1": {"app": 100, "csv": 90, "match": False},
    }
    msgs = assert_kpis_match(rec)
    assert len(msgs) == 1
    assert "100" in msgs[0] and "90" in msgs[0]
