# Bluestock MF Analytics Platform — Streamlit Dashboard (Capstone Extension B2)

**One-paragraph summary.** A Power BI-style executive dashboard built in Streamlit for the Bluestock Mutual Fund Analytics Platform. It serves 4 pages — Overview, Performance vs Nifty, Fund Detail (drill-through target), and Demographic Insights — backed by the SQLite star schema (`bluestock_mf.db`) and reconciled against processed metrics CSVs. Sidebar slicers (AMC, Category, Plan, Date Range) apply to every page; every chart carries custom tooltips; theme is fintech blue (#1D4ED8) and emerald (#10B981) on a clean white background.

---

## Table of contents

1. [Setup](#setup)
2. [Run locally](#run-locally)
3. [Run tests](#run-tests)
4. [Deployment to Streamlit Community Cloud](#deployment-to-streamlit-community-cloud)
5. [Page guide](#page-guide)
6. [Slicers & interactions](#slicers--interactions)
7. [Data lineage & reconciliation](#data-lineage--reconciliation)
8. [Docs & deliverables](#docs--deliverables)

---

## Setup

```bash
# From the repo root
cd streamlit_app

# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install pinned dependencies
pip install -r requirements.txt
```

`requirements.txt` pins: `streamlit==1.51.0`, `pandas==2.3.3`, `plotly==6.3.0`, `pytest==8.4.2`. SQLite is Python stdlib — no extra driver needed.

---

## Run locally

```bash
cd streamlit_app
streamlit run streamlit_app.py
```

The app opens at `http://localhost:8501`. Sidebar slicers on the left apply to all 4 pages; the active-filter chip bar shows your current selection at the top of each page.

---

## Run tests

```bash
cd streamlit_app
pytest tests/ -p no:phoenix
```

- `tests/test_metrics.py` — 9 pytest tests for metric definitions (KPIs, excess return, top-N funds, reconciliation against `scheme_performance.csv`).
- `tests/test_app.py` — 4 Streamlit AppTest checks: all 4 pages render, sidebar slicers present, KPI cards render, and slicer selection updates KPIs.

Use `-p no:phoenix` because the phoenix telemetry package was removed from the environment to keep test collection clean.

---

## Deployment to Streamlit Community Cloud

1. Push this branch to GitHub (main).
2. In Streamlit Community Cloud, create a new app pointing at this repo.
3. Main file path: `streamlit_app/streamlit_app.py`.
4. Requirements file: `streamlit_app/requirements.txt`.
5. Deploy. The app reads `bluestock_mf.db` from the repo root — commit the DB with the repo (or point at a public URL if >25 MB; see note below).

> **Note:** `bluestock_mf.db` (~5 MB) is included in the repo. If your Cloud deployment excludes large files, host the DB at a stable public URL and update `data_loader.py` `DB_PATH` accordingly, or use Streamlit Secrets for a remote connection string.

No secrets are required for local run or Cloud deploy — all access is read-only parameterized SQLite against the bundled DB.

---

## Page guide

| # | Page | Entry point | What you see |
|---|------|-------------|--------------|
| 1 | **Overview** | `pages/overview.py` | 5 KPI cards (Total AUM, Latest SIP Inflow, SIP YoY Growth, Total Folios, Scheme Count), SIP trend line, category mix bar, top AMCs bar, folios trend, SIP actual vs 6-month forecast |
| 2 | **Performance vs Nifty** | `pages/performance.py` | Avg returns by horizon (1yr/3yr/5yr), fund vs benchmark excess return bar (3yr), Sharpe vs Sortino risk-return scatter, ranked top-15 fund table |
| 3 | **Fund Detail** | `pages/fund_detail.py` | **Drill-through target.** Fund selector + breadcrumb/back button, metadata card, NAV history line with benchmark overlay, rolling returns bar, top-10 portfolio holdings |
| 4 | **Demographic Insights** | `pages/demographics.py` | KPI strip (volume, count, investors, avg ticket), state volume top-10, transaction type donut, age-group bar, KYC donut, transaction volume over time by type |

All pages share the same slicers and the same Plotly brand template (`theme.py` → `plotly_template()`), so colours, fonts and hover tooltips are consistent throughout.

---

## Slicers & interactions

- **Sidebar slicers:** AMC / Fund House (multiselect), Category (multiselect), Plan (Direct/Regular), Investor State (multiselect), Age Group (multiselect), Date Range (start → end). Options are read from the data, never hard-coded.
- **Active-filter chips:** shown at the top of every page so the user always sees what's filtered.
- **Reset button:** clears all slicers in one click and re-runs the page.
- **Tooltips:** every Plotly chart has a custom `hovertemplate` showing entity name, metric value + units, and period. KPI cards carry `help` text with metric definitions.
- **Drill-through:** click an AMC / category / fund to open the Fund Detail page (stored in `st.session_state["selected_fund_amfi"]`). Fund Detail has a breadcrumb + back button to return.

---

## Data lineage & reconciliation

- **Source of truth:** `bluestock_mf.db` (SQLite star schema): `dim_fund` (40 schemes), `fact_performance` (40), `fact_aum` (90), `fact_nav` (46,000), `fact_transactions` (32,778), `benchmark_indices` (8,050), `monthly_sip_inflows` (48), plus `category_inflows`, `industry_folio_count`, `portfolio_holdings`, `dim_date`.
- **Read-only access:** all queries are parameterised `SELECT`s against `mode=ro` URI connection; cached with `st.cache_data` / `st.cache_resource`. No writes, no secrets.
- **Reconciliation:** `metrics.py` defines each KPI once and `reconcile_kpis()` / `assert_kpis_match()` compare computed values against `data/processed/scheme_performance.csv` (and `fund_scorecard.csv`) so the Streamlit app never drifts from the Day 4 notebook metrics. `tests/test_metrics.py` asserts zero mismatch.
- **Currency:** INR. AUM and SIP amounts shown in ₹ Crore; returns and ratios in %.

---

## Docs & deliverables

| Doc | Location | Purpose |
|-----|----------|---------|
| Mapping (dashboard → Streamlit) | `streamlit_app/docs/mapping.md` | Visual-by-visual mapping vs Day 5 HTML dashboard + gaps |
| Walkthrough script | `streamlit_app/docs/walkthrough_script.md` | Timestamped shot list for the live demo |
| Design decisions | `streamlit_app/docs/design_decisions.md` | Why Streamlit, trade-offs, limitations, demo Q&A |
| Demo checklist | `streamlit_app/docs/demo_checklist.md` | Start app, warm cache, fallback to screenshots |

Screenshots of all 4 pages live under `streamlit_app/docs/screenshots/` for the report and deck.

---

## Related work

- Day 5 Power BI-style HTML dashboard: `dashboard/dashboard.html` (unchanged, committed as `9988607`).
- Day 4 risk & performance notebooks and metrics definitions.
- Day 3 EDA notebook (22 charts).

---

**Maintained by:** Bluestock MF Analytics capstone — extension B2 (Streamlit, 10 marks).  
**Date:** 2026-12-25
