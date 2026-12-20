"""
Day 2 - ETL Pipeline: Clean + Load into SQLite Star Schema
==========================================================
Cleans all 10 CSV datasets, writes 10 cleaned CSVs to data/processed/,
loads them into bluestock_mf.db (SQLite star schema), and runs
10 analytical SQL queries saved to queries.sql.
"""

from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = "bluestock_mf.db"
SCHEMA_PATH = Path("sql/schema.sql")
QUERIES_PATH = Path("queries.sql")

DATASETS = [
    "fund_master.csv",
    "nav_history.csv",
    "aum_by_fund_house.csv",
    "monthly_sip_inflows.csv",
    "category_inflows.csv",
    "industry_folio_count.csv",
    "scheme_performance.csv",
    "portfolio_holdings.csv",
    "investor_transactions.csv",
    "benchmark_indices.csv",
]

cleaning_log: list[str] = []


# --------------------------------------------------------------------------- #
# Cleaning functions
# --------------------------------------------------------------------------- #
def clean_nav_history(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    before = len(df)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df = df.sort_values(["amfi_code", "date"]).reset_index(drop=True)

    # Forward-fill missing NAV within each fund for holidays/weekends
    df["nav"] = df.groupby("amfi_code")["nav"].ffill()

    # Remove exact duplicates (same amfi_code + date)
    dup_count = int(df.duplicated(subset=["amfi_code", "date"]).sum())
    df = df.drop_duplicates(subset=["amfi_code", "date"]).reset_index(drop=True)

    # Validate NAV > 0
    invalid_nav = int((df["nav"] <= 0).sum())
    df = df[df["nav"] > 0].reset_index(drop=True)

    after = len(df)
    cleaning_log.append(
        f"nav_history.csv: {before} -> {after} rows "
        f"(dupes removed: {dup_count}, invalid NAV <= 0: {invalid_nav})"
    )
    return df


def clean_investor_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    before = len(df)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df = df.dropna(subset=["transaction_date"])

    # Standardise transaction_type
    valid_types = {"SIP", "Lumpsum", "Redemption"}
    df["transaction_type"] = df["transaction_type"].astype(str).str.strip().str.title()
    type_map = {"Sip": "SIP", "Lumpsum": "Lumpsum", "Redemption": "Redemption"}
    df["transaction_type"] = df["transaction_type"].replace(type_map)
    invalid_types = int((~df["transaction_type"].isin(valid_types)).sum())
    df = df[df["transaction_type"].isin(valid_types)].reset_index(drop=True)

    # Validate amount > 0
    invalid_amount = int((df["amount_inr"] <= 0).sum())
    df = df[df["amount_inr"] > 0].reset_index(drop=True)

    # KYC status enum check
    valid_kyc = {"Verified", "Pending"}
    invalid_kyc = int((~df["kyc_status"].isin(valid_kyc)).sum())

    after = len(df)
    cleaning_log.append(
        f"investor_transactions.csv: {before} -> {after} rows "
        f"(invalid types: {invalid_types}, invalid amount: {invalid_amount}, "
        f"invalid KYC: {invalid_kyc})"
    )
    return df


def clean_scheme_performance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    before = len(df)

    return_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
        "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio",
        "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct",
    ]
    for col in return_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    non_numeric = int(df[return_cols].isnull().sum().sum())

    # Expense ratio range check (0.1% – 2.5%)
    er_invalid = int(((df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)).sum())

    after = len(df)
    cleaning_log.append(
        f"scheme_performance.csv: {before} -> {after} rows "
        f"(non-numeric return cells: {non_numeric}, "
        f"expense_ratio out of range: {er_invalid})"
    )
    return df


def clean_generic(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Basic cleaning: parse dates, drop exact duplicates, report nulls."""
    df = df.copy()
    before = len(df)
    for col in df.columns:
        if df[col].dtype == object:
            # Try parsing date-like columns
            try:
                parsed = pd.to_datetime(df[col], errors="coerce")
                if parsed.notna().mean() > 0.8:
                    df[col] = parsed
            except Exception:
                pass
    dup_count = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    nulls = int(df.isnull().sum().sum())
    after = len(df)
    cleaning_log.append(
        f"{name}: {before} -> {after} rows "
        f"(dupes removed: {dup_count}, nulls remaining: {nulls})"
    )
    return df


# --------------------------------------------------------------------------- #
# Main ETL
# --------------------------------------------------------------------------- #
def main() -> None:
    cleaned: dict[str, pd.DataFrame] = {}

    print("=" * 80)
    print("CLEANING DATASETS")
    print("=" * 80)

    for name in DATASETS:
        df = pd.read_csv(RAW_DIR / name)
        if name == "nav_history.csv":
            cleaned[name] = clean_nav_history(df)
        elif name == "investor_transactions.csv":
            cleaned[name] = clean_investor_transactions(df)
        elif name == "scheme_performance.csv":
            cleaned[name] = clean_scheme_performance(df)
        else:
            cleaned[name] = clean_generic(df, name)

        # Save cleaned CSV
        out_path = PROCESSED_DIR / name
        cleaned[name].to_csv(out_path, index=False)
        print(f"Saved cleaned -> {out_path} ({len(cleaned[name])} rows)")

    print("\n" + "=" * 80)
    print("CLEANING LOG / DATA QUALITY SUMMARY")
    print("=" * 80)
    for entry in cleaning_log:
        print(f"- {entry}")

    # ------------------------------------------------------------------ #
    # Build SQLite star schema
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 80)
    print("BUILDING SQLITE STAR SCHEMA")
    print("=" * 80)

    schema_sql = """
-- ======================================================================
-- bluestock_mf.db  ·  Star Schema
-- Fact tables: fact_nav, fact_transactions, fact_performance, fact_aum
-- Dimension tables: dim_fund, dim_date
-- ======================================================================

DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS fact_performance;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS dim_fund;
DROP TABLE IF EXISTS dim_date;

-- ----------------------------------------------------------------------
-- dim_fund : one row per scheme
-- ----------------------------------------------------------------------
CREATE TABLE dim_fund (
    amfi_code          INTEGER PRIMARY KEY,
    fund_house         TEXT NOT NULL,
    scheme_name        TEXT NOT NULL,
    category           TEXT,
    sub_category       TEXT,
    plan               TEXT,
    launch_date        TEXT,
    benchmark          TEXT,
    expense_ratio_pct  REAL,
    exit_load_pct      REAL,
    min_sip_amount     INTEGER,
    min_lumpsum_amount INTEGER,
    fund_manager       TEXT,
    risk_category      TEXT,
    sebi_category_code TEXT
);

-- ----------------------------------------------------------------------
-- dim_date : one row per calendar date
-- ----------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key   TEXT PRIMARY KEY,   -- YYYY-MM-DD
    date       DATE NOT NULL UNIQUE,
    year       INTEGER,
    month      INTEGER,
    day        INTEGER,
    quarter    INTEGER,
    day_of_week TEXT,
    is_weekend INTEGER
);

-- ----------------------------------------------------------------------
-- fact_nav : daily NAV per scheme
-- ----------------------------------------------------------------------
CREATE TABLE fact_nav (
    amfi_code INTEGER NOT NULL,
    date_key  TEXT NOT NULL,
    nav       REAL NOT NULL,
    PRIMARY KEY (amfi_code, date_key),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (date_key)  REFERENCES dim_date(date_key)
);

-- ----------------------------------------------------------------------
-- fact_transactions : investor transactions
-- ----------------------------------------------------------------------
CREATE TABLE fact_transactions (
    investor_id     TEXT NOT NULL,
    transaction_date_key TEXT NOT NULL,
    amfi_code       INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    amount_inr      INTEGER NOT NULL,
    state           TEXT,
    city            TEXT,
    city_tier       TEXT,
    age_group       TEXT,
    gender          TEXT,
    annual_income_lakh REAL,
    payment_mode    TEXT,
    kyc_status      TEXT,
    PRIMARY KEY (investor_id, transaction_date_key, amfi_code),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (transaction_date_key) REFERENCES dim_date(date_key)
);

-- ----------------------------------------------------------------------
-- fact_performance : scheme performance metrics
-- ----------------------------------------------------------------------
CREATE TABLE fact_performance (
    amfi_code            INTEGER PRIMARY KEY,
    scheme_name          TEXT,
    fund_house           TEXT,
    category             TEXT,
    plan                 TEXT,
    return_1yr_pct       REAL,
    return_3yr_pct       REAL,
    return_5yr_pct       REAL,
    benchmark_3yr_pct    REAL,
    alpha                REAL,
    beta                 REAL,
    sharpe_ratio         REAL,
    sortino_ratio        REAL,
    std_dev_ann_pct      REAL,
    max_drawdown_pct     REAL,
    aum_crore            INTEGER,
    expense_ratio_pct    REAL,
    morningstar_rating   INTEGER,
    risk_grade           TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- ----------------------------------------------------------------------
-- fact_aum : AUM by fund house over time
-- ----------------------------------------------------------------------
CREATE TABLE fact_aum (
    date_key        TEXT NOT NULL,
    fund_house      TEXT NOT NULL,
    aum_lakh_crore  REAL,
    aum_crore       INTEGER,
    num_schemes     INTEGER,
    PRIMARY KEY (date_key, fund_house),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);
""".strip()

    SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    SCHEMA_PATH.write_text(schema_sql)
    print(f"Wrote schema -> {SCHEMA_PATH}")

    # Fresh database each run (reproducible ETL)
    if Path(DB_PATH).exists():
        Path(DB_PATH).unlink()

    engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

    # Split schema into individual statements (SQLite executes one at a time)
    statements = [
        stmt.strip()
        for stmt in schema_sql.split(";")
        if stmt.strip() and not stmt.strip().startswith("--")
    ]

    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))

    # dim_date from all dates across fact tables
    all_dates = pd.concat([
        cleaned["nav_history.csv"]["date"],
        cleaned["investor_transactions.csv"]["transaction_date"],
        cleaned["aum_by_fund_house.csv"].assign(
            date=pd.to_datetime(cleaned["aum_by_fund_house.csv"]["date"])
        )["date"],
        cleaned["benchmark_indices.csv"].assign(
            date=pd.to_datetime(cleaned["benchmark_indices.csv"]["date"])
        )["date"],
    ]).dropna().drop_duplicates().sort_values().reset_index(drop=True)

    dim_date = pd.DataFrame({
        "date_key": all_dates.dt.strftime("%Y-%m-%d"),
        "date": all_dates.dt.strftime("%Y-%m-%d"),
        "year": all_dates.dt.year,
        "month": all_dates.dt.month,
        "day": all_dates.dt.day,
        "quarter": all_dates.dt.quarter,
        "day_of_week": all_dates.dt.day_name(),
        "is_weekend": all_dates.dt.weekday >= 5,
    })
    dim_date.to_sql("dim_date", engine, if_exists="append", index=False)

    dim_fund = cleaned["fund_master.csv"].copy()
    dim_fund.to_sql("dim_fund", engine, if_exists="append", index=False)

    fact_nav = cleaned["nav_history.csv"].copy()
    fact_nav["date_key"] = fact_nav["date"].dt.strftime("%Y-%m-%d")
    fact_nav = fact_nav[["amfi_code", "date_key", "nav"]]
    fact_nav.to_sql("fact_nav", engine, if_exists="append", index=False)

    fact_tx = cleaned["investor_transactions.csv"].copy()
    fact_tx["transaction_date_key"] = fact_tx["transaction_date"].dt.strftime("%Y-%m-%d")
    fact_tx = fact_tx[[
        "investor_id", "transaction_date_key", "amfi_code", "transaction_type",
        "amount_inr", "state", "city", "city_tier", "age_group", "gender",
        "annual_income_lakh", "payment_mode", "kyc_status",
    ]]
    fact_tx.to_sql("fact_transactions", engine, if_exists="append", index=False)

    fact_perf = cleaned["scheme_performance.csv"].copy()
    fact_perf.to_sql("fact_performance", engine, if_exists="append", index=False)

    fact_aum = cleaned["aum_by_fund_house.csv"].copy()
    fact_aum["date_key"] = fact_aum["date"].dt.strftime("%Y-%m-%d")
    fact_aum = fact_aum[[
        "date_key", "fund_house", "aum_lakh_crore", "aum_crore", "num_schemes",
    ]]
    fact_aum.to_sql("fact_aum", engine, if_exists="append", index=False)

    # Load remaining non-star-schema datasets as-is
    cleaned["monthly_sip_inflows.csv"].to_sql("monthly_sip_inflows", engine, if_exists="append", index=False)
    cleaned["category_inflows.csv"].to_sql("category_inflows", engine, if_exists="append", index=False)
    cleaned["industry_folio_count.csv"].to_sql("industry_folio_count", engine, if_exists="append", index=False)
    cleaned["portfolio_holdings.csv"].to_sql("portfolio_holdings", engine, if_exists="append", index=False)
    cleaned["benchmark_indices.csv"].to_sql("benchmark_indices", engine, if_exists="append", index=False)

    # ------------------------------------------------------------------ #
    # Verification
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 80)
    print("VERIFICATION — ROW COUNTS (DB vs Source CSV)")
    print("=" * 80)

    table_source_map = {
        "dim_fund": "fund_master.csv",
        "fact_nav": "nav_history.csv",
        "fact_transactions": "investor_transactions.csv",
        "fact_performance": "scheme_performance.csv",
        "fact_aum": "aum_by_fund_house.csv",
        "monthly_sip_inflows": "monthly_sip_inflows.csv",
        "category_inflows": "category_inflows.csv",
        "industry_folio_count": "industry_folio_count.csv",
        "portfolio_holdings": "portfolio_holdings.csv",
        "benchmark_indices": "benchmark_indices.csv",
        "dim_date": None,
    }

    all_match = True
    with engine.connect() as conn:
        for table, source in table_source_map.items():
            row = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            if source:
                src_count = len(cleaned[source])
                match = "OK" if row == src_count else "MISMATCH"
                if row != src_count:
                    all_match = False
                print(f"{table:25} db={row:7}  source_csv={src_count:7}  {match}")
            else:
                print(f"{table:25} db={row:7}  source_csv=N/A (generated)")

    print(f"\nAll row counts match: {all_match}")

    print(f"\nDatabase -> {DB_PATH}")
    print(f"Schema   -> {SCHEMA_PATH}")

    # ------------------------------------------------------------------ #
    # 10 analytical SQL queries
    # ------------------------------------------------------------------ #
    queries = [
        ("q1_top5_funds_by_aum", """
SELECT fund_house, scheme_name, aum_crore, expense_ratio_pct, risk_grade
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;
"""),
        ("q2_avg_nav_per_month", """
SELECT strftime('%Y-%m', f.date_key) AS year_month,
       ROUND(AVG(f.nav), 4) AS avg_nav,
       COUNT(*) AS fund_count
FROM fact_nav f
GROUP BY year_month
ORDER BY year_month;
"""),
        ("q3_sip_yoy_growth", """
SELECT month,
       sip_inflow_crore,
       yoy_growth_pct
FROM (
    SELECT month, sip_inflow_crore, yoy_growth_pct,
           ROW_NUMBER() OVER (PARTITION BY substr(month,1,4) ORDER BY month) AS rn
    FROM monthly_sip_inflows
)
WHERE rn = 1
ORDER BY month;
"""),
        ("q4_transactions_by_state", """
SELECT state, city_tier, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state, city_tier
ORDER BY total_amount_inr DESC;
"""),
        ("q5_low_expense_funds", """
SELECT scheme_name, fund_house, category, expense_ratio_pct
FROM fact_performance
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct;
"""),
        ("q6_top_fund_houses_by_aum", """
SELECT fund_house, SUM(aum_crore) AS total_aum_crore, COUNT(*) AS num_schemes
FROM fact_performance
GROUP BY fund_house
ORDER BY total_aum_crore DESC;
"""),
        ("q7_funds_with_high_sharpe", """
SELECT scheme_name, fund_house, sharpe_ratio, sortino_ratio, return_3yr_pct
FROM fact_performance
WHERE sharpe_ratio > 1.0
ORDER BY sharpe_ratio DESC;
"""),
        ("q8_monthly_sip_inflow_trend", """
SELECT month, sip_inflow_crore, active_sip_accounts_crore
FROM monthly_sip_inflows
ORDER BY month;
"""),
        ("q9_transactions_by_type", """
SELECT transaction_type, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;
"""),
        ("q10_nav_volatility_by_fund", """
SELECT f.amfi_code, d.scheme_name,
       ROUND(MIN(f.nav), 4) AS min_nav,
       ROUND(MAX(f.nav), 4) AS max_nav,
       ROUND(MAX(f.nav) - MIN(f.nav), 4) AS nav_range
FROM fact_nav f
JOIN dim_fund d ON f.amfi_code = d.amfi_code
GROUP BY f.amfi_code, d.scheme_name
ORDER BY nav_range DESC
LIMIT 10;
"""),
    ]

    query_text = "-- ======================================================================\n-- Analytical Queries (bluestock_mf.db)\n-- ======================================================================\n\n"
    for title, sql in queries:
        query_text += f"-- {title}\n{sql.strip()}\n\n"

    QUERIES_PATH.write_text(query_text)
    print(f"Wrote {len(queries)} queries -> {QUERIES_PATH}")

    # Run each query and print a preview
    print("\n" + "=" * 80)
    print("QUERY PREVIEWS")
    print("=" * 80)
    with engine.connect() as conn:
        for title, sql in queries:
            print(f"\n--- {title} ---")
            result = conn.execute(text(sql))
            rows = result.fetchmany(5)
            for r in rows:
                print(r)
            if not rows:
                print("(no rows)")

    print("\nETL complete.")


if __name__ == "__main__":
    main()
