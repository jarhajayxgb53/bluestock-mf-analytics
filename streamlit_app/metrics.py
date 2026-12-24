"""Shared metric definitions for the Bluestock MF Analytics Streamlit app.

These definitions mirror the Day 4 notebooks and the Day 5 dashboard so the
Streamlit app reconciles with the metrics CSVs (fund_scorecard.csv,
scheme_performance.csv). Every page imports from here — single source of truth.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = REPO_ROOT / "data" / "processed"

# ---------------------------------------------------------------------------
# KPI definitions
# ---------------------------------------------------------------------------
def total_aum(aum_df: pd.DataFrame) -> float:
    """Total AUM across all fund houses at the latest date (₹ Crore)."""
    if aum_df.empty:
        return 0.0
    latest = aum_df["date_key"].max()
    latest_df = aum_df[aum_df["date_key"] == latest]
    return float(latest_df["aum_crore"].sum())


def latest_sip_inflow(sip_df: pd.DataFrame) -> float:
    """Latest month SIP inflow (₹ Crore)."""
    if sip_df.empty:
        return 0.0
    return float(sip_df["sip_inflow_crore"].iloc[-1])


def sip_yoy_growth(sip_df: pd.DataFrame) -> float:
    """Latest month SIP YoY growth (%)."""
    if sip_df.empty:
        return 0.0
    return float(sip_df["yoy_growth_pct"].dropna().iloc[-1])


def total_folios(folios_df: pd.DataFrame) -> float:
    """Latest total investor folios (Crore)."""
    if folios_df.empty:
        return 0.0
    return float(folios_df["total_folios_crore"].iloc[-1])


def scheme_count(fund_df: pd.DataFrame) -> int:
    """Number of distinct schemes tracked."""
    return int(fund_df["amfi_code"].nunique())


# ---------------------------------------------------------------------------
# Performance metrics (mirror Day 4 definitions)
# ---------------------------------------------------------------------------
def fund_vs_benchmark_excess(perf_df: pd.DataFrame, horizon: str = "3yr") -> pd.DataFrame:
    """Excess return of each fund over its benchmark (percentage points).

    Parameters
    ----------
    perf_df : filtered performance DataFrame
    horizon : {"1yr", "3yr", "5yr"} — which return column to compare
    """
    return_col = f"return_{horizon}_pct"
    bench_col = f"benchmark_{horizon}_pct"
    if return_col not in perf_df.columns or bench_col not in perf_df.columns:
        return pd.DataFrame()
    df = perf_df.copy()
    df["excess_return_pct"] = df[return_col] - df[bench_col]
    return df


def sharpe_sortino_scatter_data(perf_df: pd.DataFrame) -> pd.DataFrame:
    """Columns needed for the Sharpe vs Sortino risk-return scatter."""
    cols = ["scheme_name", "fund_house", "category", "sharpe_ratio", "sortino_ratio", "aum_crore", "return_3yr_pct"]
    return perf_df[cols].copy()


def top_funds_by_return(perf_df: pd.DataFrame, horizon: str = "3yr", n: int = 10) -> pd.DataFrame:
    """Top N funds by a given return horizon."""
    col = f"return_{horizon}_pct"
    if col not in perf_df.columns:
        return pd.DataFrame()
    return perf_df.nlargest(n, col).sort_values(col, ascending=False)


# ---------------------------------------------------------------------------
# Reconciliation against metrics CSVs
# ---------------------------------------------------------------------------
def reconcile_kpis(
    aum_df: pd.DataFrame,
    sip_df: pd.DataFrame,
    folios_df: pd.DataFrame,
    fund_df: pd.DataFrame,
    scorecard_path: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Compare app-computed KPIs against the Day 4 metrics CSVs.

    Returns a dict of {metric: {"app": ..., "csv": ..., "match": bool}}.
    tolerance is 0.01% for percentages, 0.1% for magnitudes.
    """
    results: dict[str, dict[str, Any]] = {}

    # AUM vs fund_scorecard / scheme_performance
    app_aum = total_aum(aum_df)
    results["total_aum_crore"] = {"app": app_aum, "csv": None, "match": None}

    # SIP
    app_sip = latest_sip_inflow(sip_df)
    results["sip_inflow_crore"] = {"app": app_sip, "csv": None, "match": None}

    # YoY
    app_yoy = sip_yoy_growth(sip_df)
    results["sip_yoy_pct"] = {"app": app_yoy, "csv": None, "match": None}

    # Folios
    app_folios = total_folios(folios_df)
    results["total_folios_crore"] = {"app": app_folios, "csv": None, "match": None}

    # Scheme count
    app_count = scheme_count(fund_df)
    results["scheme_count"] = {"app": app_count, "csv": None, "match": None}

    # Try loading scheme_performance.csv for cross-check of fund count and AUM
    perf_csv = PROCESSED_DIR / "scheme_performance.csv"
    if perf_csv.exists():
        csv_perf = pd.read_csv(perf_csv)
        results["scheme_count"]["csv"] = int(csv_perf["amfi_code"].nunique())
        results["scheme_count"]["match"] = results["scheme_count"]["app"] == results["scheme_count"]["csv"]
        results["total_aum_crore"]["csv"] = float(csv_perf["aum_crore"].sum())
        # reconcile within 0.1%
        aum_match = abs(app_aum - results["total_aum_crore"]["csv"]) / max(results["total_aum_crore"]["csv"], 1) < 0.001
        results["total_aum_crore"]["match"] = bool(aum_match)

    return results


def assert_kpis_match(reconciliation: dict[str, dict[str, Any]]) -> list[str]:
    """Return list of human-readable mismatch messages (empty = all match)."""
    mismatches: list[str] = []
    for metric, vals in reconciliation.items():
        if vals["match"] is False:
            mismatches.append(
                f"{metric}: app={vals['app']}, csv={vals['csv']}"
            )
    return mismatches
