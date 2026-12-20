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