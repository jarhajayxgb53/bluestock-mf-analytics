# Streamlit App Build Plan — Bluestock MF Analytics Platform (Capstone Extension B2)

## Source of Truth (existing data)
- SQLite star schema: `bluestock_mf.db` — tables: dim_fund, dim_date, fact_nav, fact_transactions, fact_performance, fact_aum, portfolio_holdings, benchmark_indices, monthly_sip_inflows, category_inflows, industry_folio_count
- Processed CSVs in `data/processed/` (same data, used for reconciliation checks)
- Existing Day 5 dashboard: `dashboard/dashboard.html` (4 pages: Market Overview, Fund Performance & Risk, Investor Demographics, Portfolio Holdings)

## App Pages (matching dashboard spec)
| Page | Streamlit equivalent | Key visuals |
|------|---------------------|-------------|
| 1. Overview | `overview.py` | KPI cards (Total AUM, Monthly SIP, SIP YoY, Total Folios, Schemes), trend chart (SIP inflow), category mix (bar), top AMCs (bar) |
| 2. Performance vs Nifty | `performance.py` | Returns 1yr/3yr/5yr, fund vs benchmark excess return, risk-return scatter (Sharpe vs Sortino), ranked fund table |
| 3. Fund Detail | `fund_detail.py` | Drill-through target: NAV history line, rolling returns, benchmark overlay, fund metadata card |
| 4. Demographic Insights | `demographics.py` | State volume, transaction type, age group, KYC status — one takeaway per chart |

## Interactions
- **Slicers** (sidebar, apply to all pages): AMC (multiselect), Category (multiselect), Plan (multiselect), Date Range (start/end). Reset button. Active filters badge/chip bar.
- **Tooltips**: custom Plotly hover with entity name, metric + units, period. KPI cards with help-text metric definitions.
- **Drill-through**: clicking an AMC/category/fund opens filtered view. Back button + breadcrumb. Streamlit 1.51 supports selection events (`on_select`) for Plotly charts; fallback to selectbox if not supported.

## Design System
- Palette: navy #0B2545 (text/headers), royal blue #1D4ED8 (main series), emerald #10B981 (accents/outperformance), slate #64748B (benchmark), rose #E11D48 (negative only), #F8FAFC (background)
- `.streamlit/config.toml` theme + one shared Plotly template
- Read-only parameterized data access; no secrets

## Engineering
- Modules: `data_loader.py`, `metrics.py`, `filters.py`, `charts.py`, `theme.py`
- Type hints, docstrings, ruff-linted
- `st.cache_data` on loads; pre-aggregations for slicer speed
- Pinned `requirements.txt` (streamlit, plotly, pandas, sqlite3 stdlib)
- Tests: `tests/test_metrics.py` (pytest), `tests/test_app.py` (Streamlit AppTest — all 4 pages render + slicer updates KPIs)

## Deliverables
- Project tree, app entry `streamlit_app.py`, pages/, source/, tests/
- `README.md`, `docs/mapping.md`, `docs/walkthrough_script.md`, `docs/design_decisions.md`, `docs/demo_checklist.md`
- Page screenshots for report/deck

## Assumptions
- Currency: INR (amounts in ₹ Crore or ₹ as appropriate)
- AUM in fact_aum is `aum_crore` (₹ Crore)
- Dates: fact_nav uses date_key (TEXT) joinable to dim_date.date; transactions use transaction_date_key
- Benchmark for Performance vs Nifty: NIFTY 50 / NIFTY 100 from benchmark_indices

## Open Questions (ask one at a time)
None blocking — proceeding with data as-is.

---
