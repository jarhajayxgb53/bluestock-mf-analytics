# Data Dictionary — Bluestock MF Analytics Platform

**Project:** MF Analytics Platform (Bluestock Fintech Individual Capstone)  
**Database:** `bluestock_mf.db` (SQLite star schema)  
**Source:** AMFI India · mfapi.in · 10 CSV datasets  
**Day 2 deliverable:** cleaned CSVs + SQLite load + analytical queries

---

## Star Schema Overview

| Table | Type | Rows | Description |
|-------|------|------|-------------|
| `dim_fund` | Dimension | 40 | One row per mutual fund scheme |
| `dim_date` | Dimension | 1,297 | Calendar date dimension |
| `fact_nav` | Fact | 46,000 | Daily NAV per scheme |
| `fact_transactions` | Fact | 32,778 | Investor transactions |
| `fact_performance` | Fact | 40 | Scheme risk/performance metrics |
| `fact_aum` | Fact | 90 | AUM by fund house over time |
| `monthly_sip_inflows` | Source | 48 | Monthly SIP inflow aggregates |
| `category_inflows` | Source | 144 | Category-wise net inflows |
| `industry_folio_count` | Source | 21 | Industry folio counts |
| `portfolio_holdings` | Source | 322 | Scheme portfolio holdings |
| `benchmark_indices` | Source | 8,050 | Benchmark index daily values |

---

## dim_fund — Scheme Dimension

One row per scheme. Primary key: `amfi_code`.

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `amfi_code` | INTEGER | Unique AMFI scheme code (6-digit) | fund_master.csv |
| `fund_house` | TEXT | Asset Management Company name | fund_master.csv |
| `scheme_name` | TEXT | Full scheme name | fund_master.csv |
| `category` | TEXT | SEBI category (Equity / Debt) | fund_master.csv |
| `sub_category` | TEXT | SEBI sub-category (Large Cap, Liquid, etc.) | fund_master.csv |
| `plan` | TEXT | Plan type (Direct / Regular) | fund_master.csv |
| `launch_date` | TEXT | Scheme launch date (YYYY-MM-DD) | fund_master.csv |
| `benchmark` | TEXT | Benchmark index (e.g., NIFTY 100 TRI) | fund_master.csv |
| `expense_ratio_pct` | REAL | Annual expense ratio (%) | fund_master.csv |
| `exit_load_pct` | REAL | Exit load percentage (%) | fund_master.csv |
| `min_sip_amount` | INTEGER | Minimum SIP amount (₹) | fund_master.csv |
| `min_lumpsum_amount` | INTEGER | Minimum lumpsum amount (₹) | fund_master.csv |
| `fund_manager` | TEXT | Fund manager name(s) | fund_master.csv |
| `risk_category` | TEXT | Risk grade (Low / Moderate / High / Very High) | fund_master.csv |
| `sebi_category_code` | TEXT | SEBI category code (e.g., EC01) | fund_master.csv |

---

## dim_date — Date Dimension

One row per calendar date. Primary key: `date_key`.

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `date_key` | TEXT | Date key (YYYY-MM-DD) | Generated |
| `date` | DATE | Calendar date | Generated |
| `year` | INTEGER | Year | Generated |
| `month` | INTEGER | Month (1–12) | Generated |
| `day` | INTEGER | Day of month | Generated |
| `quarter` | INTEGER | Quarter (1–4) | Generated |
| `day_of_week` | TEXT | Day name (Monday…Sunday) | Generated |
| `is_weekend` | INTEGER | 1 if Saturday/Sunday, else 0 | Generated |

---

## fact_nav — Daily NAV Fact

Daily NAV per scheme. Composite primary key: (`amfi_code`, `date_key`).

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `amfi_code` | INTEGER | FK → dim_fund.amfi_code | nav_history.csv |
| `date_key` | TEXT | FK → dim_date.date_key | nav_history.csv |
| `nav` | REAL | Net Asset Value (₹) | nav_history.csv |

**Cleaning applied:** dates parsed to datetime, sorted by `amfi_code` + `date`, missing NAV forward-filled for holidays/weekends, duplicates removed, NAV > 0 validated.

---

## fact_transactions — Investor Transactions Fact

Investor-level transactions. Composite primary key: (`investor_id`, `transaction_date_key`, `amfi_code`).

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `investor_id` | TEXT | Unique investor identifier | investor_transactions.csv |
| `transaction_date_key` | TEXT | FK → dim_date.date_key | investor_transactions.csv |
| `amfi_code` | INTEGER | FK → dim_fund.amfi_code | investor_transactions.csv |
| `transaction_type` | TEXT | SIP / Lumpsum / Redemption | investor_transactions.csv |
| `amount_inr` | INTEGER | Transaction amount (₹) | investor_transactions.csv |
| `state` | TEXT | Investor state | investor_transactions.csv |
| `city` | TEXT | Investor city | investor_transactions.csv |
| `city_tier` | TEXT | City tier (T30 / B30) | investor_transactions.csv |
| `age_group` | TEXT | Investor age group | investor_transactions.csv |
| `gender` | TEXT | Investor gender | investor_transactions.csv |
| `annual_income_lakh` | REAL | Annual income (₹ lakh) | investor_transactions.csv |
| `payment_mode` | TEXT | Payment mode (UPI / Cheque / etc.) | investor_transactions.csv |
| `kyc_status` | TEXT | KYC status (Verified / Pending) | investor_transactions.csv |

**Cleaning applied:** transaction_type standardised to SIP/Lumpsum/Redemption, amount > 0 validated, dates parsed, KYC status enum checked (Verified/Pending).

---

## fact_performance — Scheme Performance Fact

One row per scheme with risk/return metrics. Primary key: `amfi_code`.

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `amfi_code` | INTEGER | FK → dim_fund.amfi_code | scheme_performance.csv |
| `scheme_name` | TEXT | Scheme name | scheme_performance.csv |
| `fund_house` | TEXT | Fund house name | scheme_performance.csv |
| `category` | TEXT | Scheme category | scheme_performance.csv |
| `plan` | TEXT | Plan type | scheme_performance.csv |
| `return_1yr_pct` | REAL | 1-year return (%) | scheme_performance.csv |
| `return_3yr_pct` | REAL | 3-year return (%) | scheme_performance.csv |
| `return_5yr_pct` | REAL | 5-year return (%) | scheme_performance.csv |
| `benchmark_3yr_pct` | REAL | Benchmark 3-year return (%) | scheme_performance.csv |
| `alpha` | REAL | Alpha vs benchmark | scheme_performance.csv |
| `beta` | REAL | Beta vs benchmark | scheme_performance.csv |
| `sharpe_ratio` | REAL | Sharpe ratio | scheme_performance.csv |
| `sortino_ratio` | REAL | Sortino ratio | scheme_performance.csv |
| `std_dev_ann_pct` | REAL | Annualised standard deviation (%) | scheme_performance.csv |
| `max_drawdown_pct` | REAL | Maximum drawdown (%) | scheme_performance.csv |
| `aum_crore` | INTEGER | Assets under management (₹ crore) | scheme_performance.csv |
| `expense_ratio_pct` | REAL | Expense ratio (%) | scheme_performance.csv |
| `morningstar_rating` | INTEGER | Morningstar star rating (1–5) | scheme_performance.csv |
| `risk_grade` | TEXT | Risk grade | scheme_performance.csv |

**Cleaning applied:** return columns validated as numeric, expense_ratio range checked (0.1% – 2.5%).

---

## fact_aum — AUM by Fund House Fact

AUM per fund house per date. Composite primary key: (`date_key`, `fund_house`).

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `date_key` | TEXT | FK → dim_date.date_key | aum_by_fund_house.csv |
| `fund_house` | TEXT | Fund house name | aum_by_fund_house.csv |
| `aum_lakh_crore` | REAL | AUM (₹ lakh crore) | aum_by_fund_house.csv |
| `aum_crore` | INTEGER | AUM (₹ crore) | aum_by_fund_house.csv |
| `num_schemes` | INTEGER | Number of schemes | aum_by_fund_house.csv |

---

## monthly_sip_inflows — SIP Inflow Aggregate

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `month` | TEXT | Month (YYYY-MM) | monthly_sip_inflows.csv |
| `sip_inflow_crore` | INTEGER | Monthly SIP inflow (₹ crore) | monthly_sip_inflows.csv |
| `active_sip_accounts_crore` | REAL | Active SIP accounts (crore) | monthly_sip_inflows.csv |
| `new_sip_accounts_lakh` | REAL | New SIP accounts (lakh) | monthly_sip_inflows.csv |
| `sip_aum_lakh_crore` | REAL | SIP AUM (₹ lakh crore) | monthly_sip_inflows.csv |
| `yoy_growth_pct` | REAL | YoY growth (%) | monthly_sip_inflows.csv |

---

## category_inflows — Category-wise Net Inflows

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `month` | TEXT | Month (YYYY-MM) | category_inflows.csv |
| `category` | TEXT | Fund category | category_inflows.csv |
| `net_inflow_crore` | REAL | Net inflow (₹ crore) | category_inflows.csv |

---

## industry_folio_count — Industry Folio Counts

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `month` | TEXT | Month (YYYY-MM) | industry_folio_count.csv |
| `total_folios_crore` | REAL | Total folios (crore) | industry_folio_count.csv |
| `equity_folios_crore` | REAL | Equity folios (crore) | industry_folio_count.csv |
| `debt_folios_crore` | REAL | Debt folios (crore) | industry_folio_count.csv |
| `hybrid_folios_crore` | REAL | Hybrid folios (crore) | industry_folio_count.csv |
| `others_folios_crore` | REAL | Other folios (crore) | industry_folio_count.csv |

---

## portfolio_holdings — Scheme Portfolio Holdings

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `amfi_code` | INTEGER | FK → dim_fund.amfi_code | portfolio_holdings.csv |
| `stock_symbol` | TEXT | Stock ticker symbol | portfolio_holdings.csv |
| `stock_name` | TEXT | Stock company name | portfolio_holdings.csv |
| `sector` | TEXT | Stock sector | portfolio_holdings.csv |
| `weight_pct` | REAL | Portfolio weight (%) | portfolio_holdings.csv |
| `market_value_cr` | REAL | Market value (₹ crore) | portfolio_holdings.csv |
| `current_price_inr` | REAL | Current stock price (₹) | portfolio_holdings.csv |
| `portfolio_date` | TEXT | Holdings snapshot date | portfolio_holdings.csv |

---

## benchmark_indices — Benchmark Index Values

| Column | Type | Business Definition | Source |
|--------|------|---------------------|--------|
| `date` | TEXT | Date (YYYY-MM-DD) | benchmark_indices.csv |
| `index_name` | TEXT | Index name (e.g., NIFTY50) | benchmark_indices.csv |
| `close_value` | REAL | Closing index value | benchmark_indices.csv |

---

## Data Quality Notes (Day 2)

- **nav_history.csv**: 46,000 rows, 0 duplicates, 0 invalid NAVs, 0 missing values after cleaning.
- **monthly_sip_inflows.csv**: 12 null values in `yoy_growth_pct` (first year has no prior-year comparison).
- **scheme_performance.csv**: All expense ratios within 0.1% – 2.5% range; all return columns numeric.
- **investor_transactions.csv**: All transaction types standardised (SIP/Lumpsum/Redemption); all amounts > 0; KYC status limited to Verified/Pending.

---

## Foreign Key Relationships

- `fact_nav.amfi_code` → `dim_fund.amfi_code`
- `fact_nav.date_key` → `dim_date.date_key`
- `fact_transactions.amfi_code` → `dim_fund.amfi_code`
- `fact_transactions.transaction_date_key` → `dim_date.date_key`
- `fact_performance.amfi_code` → `dim_fund.amfi_code`
- `fact_aum.date_key` → `dim_date.date_key`
