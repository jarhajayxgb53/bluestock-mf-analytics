# Demo Checklist — Bluestock MF Analytics Streamlit App

Run through this before the live walkthrough. ~5 minutes.

---

## Pre-demo (day before / morning of)

- [ ] Repo is on this machine at `c:/Users/Ajay/Desktop/coding/BLUESTOCK INTERN`
- [ ] `bluestock_mf.db` present at repo root (~5 MB)
- [ ] Virtual env created and activated: `.venv\Scripts\activate`
- [ ] Dependencies installed: `pip install -r streamlit_app/requirements.txt`
- [ ] Tests pass: `cd streamlit_app && pytest tests/ -p no:phoenix` → 13/13 green
- [ ] Screenshots generated under `streamlit_app/docs/screenshots/` (fallback)

---

## Start the app

- [ ] `cd streamlit_app && streamlit run streamlit_app.py`
- [ ] Wait for "You can now view your app on your local network"
- [ ] Open `http://localhost:8501` in a browser (full screen, zoomed to fit)
- [ ] Confirm header band reads "Bluestock MF Analytics"

---

## Warm the cache (first load is slowest)

- [ ] Click each page once: Overview → Performance vs Nifty → Fund Detail → Demographic Insights → back to Overview
- [ ] Confirm no exceptions, no missing charts

---

## Verify each page

### Page 1 — Overview
- [ ] 5 KPI cards render (Total AUM, Latest SIP Inflow, SIP YoY Growth, Total Folios, Scheme Count)
- [ ] KPI help tooltips show metric definitions
- [ ] SIP trend line renders with custom tooltip
- [ ] Category mix bar, top-AMCs bar, folios trend render
- [ ] SIP actual vs 6-month forecast renders (solid + dashed)

### Page 2 — Performance vs Nifty
- [ ] Avg 1yr / 3yr / 5yr return cards render
- [ ] Excess return bar renders (emerald / rose)
- [ ] Sharpe vs Sortino scatter renders with custom hover tooltip
- [ ] Ranked top-15 fund table renders with ₹ formatting

### Page 3 — Fund Detail (drill-through target)
- [ ] Fund selector renders
- [ ] Metadata card renders (fund house, category, plan, AUM, expense ratio)
- [ ] NAV history line + benchmark overlay renders
- [ ] Rolling returns bar renders
- [ ] Top-10 portfolio holdings bar renders
- [ ] Back button returns to previous page

### Page 4 — Demographic Insights
- [ ] KPI strip (volume, count, investors, avg ticket) renders
- [ ] State volume top-10 bar renders
- [ ] Transaction type donut renders
- [ ] Age group bar renders
- [ ] KYC donut renders
- [ ] Transaction volume over time by type renders

---

## Verify slicers (apply to all pages)

- [ ] Open AMC multiselect → pick one fund house → KPI cards update
- [ ] Active-filter chip bar appears: `AMC: <name>`
- [ ] Switch pages → filter persists on each page
- [ ] Open Category / Plan / State / Age Group → each filters its respective charts
- [ ] Change Date Range → charts re-slice to window
- [ ] Click 🔄 Reset All Filters → chips cleared, KPIs return to all-India totals

---

## Verify interactions

- [ ] From Performance vs Nifty ranked table, click a fund → Fund Detail opens with that fund pre-selected
- [ ] Fund Detail breadcrumb + back button works
- [ ] Hover every chart → custom tooltip shows entity + value + units + period
- [ ] Colours consistent: royal blue #1D4ED8 primary, emerald #10B981 accent/outperformance, rose #E11D48 negative only

---

## Fallback (if live app fails)

- [ ] Screenshots exist under `streamlit_app/docs/screenshots/` for all 4 pages
- [ ] Narrate the walkthrough script (`docs/walkthrough_script.md`) using screenshots
- [ ] Mention tests pass (13/13) as proof the app is verified

---

## Sign-off

Demo ready: ☐  Date: __________  Tester: __________
