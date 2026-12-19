04477ca Day 1: Data ingestion complete
- Project folder structure: data/raw, data/processed, notebooks, sql, dashboard, reports
- 10 CSV datasets ingested from BLUESTOCKES INTERNSHIP PROJECT
- data_ingestion.py: loads all 10 CSVs, prints shape/dtypes/head, flags anomalies
- live_nav_fetch.py: fetches live NAV from mfapi.in for 6 schemes, saves HDFC top 100 direct history
- fund master exploration: unique fund houses, categories, sub-categories, risk grades
- AMFI code validation: every fund_master code exists in nav_history (40/40 match)
- requirements.txt with pandas, numpy, matplotlib, seaborn, plotly, sqlalchemy, requests, scipy, jupyter
