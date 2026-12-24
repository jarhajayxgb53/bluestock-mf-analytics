# Design Decisions — Bluestock MF Analytics Streamlit App

**Why Streamlit, key trade-offs, limitations, and demo Q&A.** Companion to
`mapping.md` (visual mapping) and `walkthrough_script.md` (demo shot list).

---

## Why Streamlit (vs the Day 5 HTML dashboard)

| Criterion | Decision | Rationale |
|---|---|---|
| Framework | Streamlit 1.51.0 | Pure Python, no JS/HTML/CSS needed; version-controlled like the notebooks; `st.session_state` gives drill-through for free. |
| Charts | Plotly 6.3.0 + one shared template (`theme.py`) | Consistent brand palette + tooltips across all 4 pages; interactive hover by default. |
| Data | Read-only SQLite (`bluestock_mf.db`, `mode=ro`) | Same star schema as Day 4/5; no ETL at runtime; `st.cache_data` / `st.cache_resource` make slicer changes instant. |
| Metrics | Single source of truth in `metrics.py` | Mirrors Day 4 notebook definitions; reconciled against `scheme_performance.csv` so Streamlit never drifts from the analytical baseline. |
| Tests | pytest + Streamlit AppTest | `test_metrics.py` (9) validates KPI math; `test_app.py` (4) validates page render + slicer→KPI interaction. |
| Theme | `.streamlit/config.toml` + `plotly_template()` | Fintech blue #1D4ED8 primary, emerald #10B981 accent, rose #E11D48 negative-only, navy #0B2545 text, #F8FAFC background. |

---

## Trade-offs accepted

1. **No Power BI choropleth / sunburst.** The Day 5 HTML dashboard had an India
   state choropleth and a portfolio sector→stock sunburst. Streamlit/Plotly can
   do both, but they weren't required for the 4-page spec and the state-volume
   bar + top-10 holdings bar cover the same business insight. Listed as a known
   gap in `mapping.md`.

2. **Light theme only.** `.streamlit/config.toml` locks the light theme
   (primaryColor #1D4ED8, background #F8FAFC, text #0B2545). Rationale: the
   deck and report are print-friendly; a dark-mode toggle is a v2 enhancement.

3. **Sidebar slicers, no URL sync.** Filter state lives in
   `st.session_state`, not query params, so refreshing resets filters. Acceptable
   for a demo; adding `st.query_params` sync is a v2 enhancement.

4. **DB committed to repo.** `bluestock_mf.db` (~5 MB) is tracked in git. For
   Streamlit Community Cloud, large-file limits may require hosting the DB at a
   public URL and updating `data_loader.py` `DB_PATH`. Documented in `README.md`.

5. **No secrets.** All data access is read-only parameterized SQLite against the
   bundled DB — nothing sensitive, no API keys, no secrets.toml needed.

---

## Limitations (honest, for demo Q&A)

- **Single-user / local state:** `st.session_state` is per-session; two reviewers
  opening the app get independent filter states (a feature, not a bug, for a
  demo).
- **No real-time data:** NAV and transactions load from the static DB. `live_nav_fetch.py`
  exists in the repo but isn't wired into the Streamlit app (out of scope for B2).
- **AppTest clicks use widget keys:** nav buttons are keyed `nav_<label>`; if the
  label text changes, `tests/test_app.py` needs the same edit. Kept in sync by
  convention.
- **Plotly `width="stretch"` deprecation:** Streamlit 1.51 replaced
  `use_container_width=True` with `width="stretch"`; all `st.plotly_chart` calls
  use the new API.
- **DB size:** ~5 MB SQLite file in git — fine for this capstone, not for a
  production multi-GB warehouse.

---

## Demo Q&A (anticipated)

**Q: "Where does the data live?"**
A: `bluestock_mf.db` in the repo root — SQLite star schema (dim_fund 40 rows,
fact_nav 46k, fact_transactions 33k, etc.). Read-only parameterized access; no
writes, no secrets.

**Q: "Is it reconciled with the Day 4 notebooks?"**
A: Yes. `metrics.py` defines every KPI once, mirroring Day 4 definitions.
`tests/test_metrics.py` runs `assert_kpis_match()` against
`data/processed/scheme_performance.csv` — zero mismatch required.

**Q: "Can I deploy this to Streamlit Community Cloud?"**
A: Yes. Main file: `streamlit_app/streamlit_app.py`; requirements:
`streamlit_app/requirements.txt`. Commit the DB with the repo (or host at a
public URL if >25 MB). No secrets required.

**Q: "How is this different from the Day 5 HTML dashboard?"**
A: Day 5 (`dashboard/dashboard.html`) is a static Power BI-style HTML file with
no live filtering. The Streamlit app adds sidebar slicers applying to all 4
pages, custom tooltips on every chart, drill-through (click AMC/category/fund →
Fund Detail), and an automated test suite. The HTML dashboard is unchanged.

**Q: "Any gaps vs Power BI?"**
A: Choropleth map and sunburst weren't replicated; state-volume bar and
top-10-holdings bar cover the same insights. Listed in `mapping.md`.
