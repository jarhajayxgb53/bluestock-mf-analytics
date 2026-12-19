MF Analytics Platform
Bluestock Fintech · Individual Capstone
46k NAV · ₹12.5L Cr AUM
10
AMCs
40
Schemes
46k+
Daily NAV
32k
Transactions
₹31k Cr
SIP inflow (Dec '25)
5k
Investors · 12 states
Project DNA · Full‑stack Data Pipeline
Build a full‑stack Mutual Fund Analytics Platform using publicly available Indian mutual fund data from AMFI India and mfapi.in. Design and implement a complete data pipeline: ingest raw NAV, AUM, and SIP data → clean & load into relational DB → exploratory & performance analytics → interactive Power BI / Tableau dashboard.

10 Real AMCs · SBI, HDFC, ICICI, Nippon, Kotak, Axis, ABSL, UTI, Mirae, DSP
AUM anchor: SBI ₹12.5L Cr · SIP ₹31,002 Cr (Dec '25)
ETL Pipeline · Star Schema
Extract · mfapi.in REST + 10 real CSVs
Transform · pandas cleaning, NAV imputation, derived metrics
Load · SQLite / PostgreSQL (SQLAlchemy)
Star schema · 5+ tables dim_fund fact_nav fact_aum fact_sip fact_transactions
etl_pipeline.py · automated scheduling
01_fund_master02_nav_history03_aum_by_fund_house 04_monthly_sip05_category_inflows06_folio_count 07_scheme_performance08_transactions09_holdings10_benchmark
normalised · fully joinable for BI
Risk & Performance Metrics
Sharpe · Sortino · Alpha
VaR 95% · Max Drawdown
Beta vs Nifty 50
Rolling CAGR (1/3/5Y)
Correlation · Normality tests
fund_sharpe_ranks.csv · var_drawdown_summary.csv
BI Dashboard · 4 pages
Market overview
Fund perf. & risk
Investor demo
Portfolio holdings
KPI cards · forecast trend
Sharpe vs Sortino scatter
Choropleth · SIP/Lumpsum pie
Sunburst · sector concentration
“Mid‑cap funds outperformed large‑cap by 3.2% alpha (3Y)”
Demographics · Benchmark
31% investors under 30highest SIP Tier‑2 cities +19% YoYgrowing 2.5x faster MH, KA, TN, DL, GJtop 5 states Nifty 50 · Nifty 100 · BSE SmallCaptracking error
Benchmark comparison chart (O7) with interactive tooltips
Core Objectives & Deliverables
O1 · Python ETL (.py)
O2 · schema.sql
O3 · EDA notebook · 15+ charts
O4 · Metrics notebook + CSVs
O5 · .pbix / .twbx dashboard
O6 · Demographic insights
O7 · Benchmark comparison
O8 · PDF report + 12‑slide deck
Milestone & Execution Roadmap (7 days)
Day 1-2 ETL + SQLite Day 3 Star schema + EDA Day 4 Risk metrics Day 5 Dashboard build Day 6 Demographics · benchmark Day 7 Docs · deck · GitHub
Power BI · Tableau 4 pages Slicers · tooltips · drill‑through Recorded walkthrough Fintech blue+emerald Live demo ready
AMFI India · mfapi.in · NSE/BSE public
GitHub: /etl /notebooks /dashboard /docs
Bluestock Fintech · Capstone
Dec 2025 · SIP ₹31,002 Cr milestone
0