# Walkthrough Script — Bluestock MF Analytics Streamlit Demo

**Audience:** reviewer / panel (capstone extension B2, 10 marks)  
**Total length:** ~5–6 minutes (live)  
**Fallback:** if the live app or DB won't load, use the screenshots under
`streamlit_app/docs/screenshots/` and narrate the same script.

---

## Pre-demo setup (~1 min, off-camera)

1. Open terminal at repo root: `c:/Users/Ajay/Desktop/coding/BLUESTOCK INTERN`
2. Activate venv: `.venv\Scripts\activate`
3. `cd streamlit_app && streamlit run streamlit_app.py`
4. Wait for "You can now view your app" → open `http://localhost:8501`
5. Confirm: header band shows "Bluestock MF Analytics", sidebar slicers on left,
   Overview page active, 5 KPI cards render with ₹ Crore values.

---

## Shot list (timestamped)

### 0:00–0:30 — Open + Overview (Page 1)

**Say:** "This is the Bluestock MF Analytics executive dashboard, built entirely
in Streamlit. It reads the same SQLite star schema as our Day 4/5 work — 40
schemes, 46k NAV rows, 33k transactions — and reconciles every KPI against the
processed CSVs so the numbers never drift from the notebook."

**Click through:**
- Notice the header band (navy #0B2545 text, royal blue #1D4ED8 accent).
- Notice the 5 KPI cards: Total AUM, Latest SIP Inflow, SIP YoY Growth,
  Total Folios, Scheme Count. Hover each for the `help` definition.
- Notice the sidebar slicers: AMC, Category, Plan, State, Age Group, Date
  Range — all apply to every page.
- Notice active-filter chips (empty by default) at the top of the page.
- Notice SIP trend line, category mix bar, top-AMCs bar, folios trend,
  SIP actual vs 6-month forecast — each with a custom tooltip (entity + value +
  units + period).

**Demo move:** Hover the SIP trend line to show the tooltip; click a KPI card's
help icon to show the metric definition.

---

### 0:30–1:30 — Slicers apply to every page (the "Power BI slicer" moment)

**Say:** "Every slicer in the sidebar filters all 4 pages at once — just like a
Power BI report. Let me pick one AMC."

**Click through:**
1. Open the **AMC / Fund House** multiselect → pick one fund house (e.g. the
   first option).
2. Watch the KPI cards update instantly (Total AUM, SIP inflow shrink to that
   AMC).
3. Watch the active-filter chip bar appear at the top: `AMC: <name>`.
4. Click **Performance vs Nifty** → returns and excess-return bar now show only
   that AMC's funds.
5. Click **Fund Detail** → fund selector shows only that AMC's schemes.
6. Click **Demographic Insights** → state volume and transaction charts reflect
   that AMC's investors.
7. Click **🔄 Reset All Filters** → chips disappear, KPIs return to all-India
   totals.

**Demo move:** Reset at the end so the next shot starts clean.

---

### 1:30–2:30 — Performance vs Nifty (Page 2)

**Say:** "Page 2 compares every fund against its benchmark — NIFTY 50 / NIFTY
100 — the core of a mutual fund analytics platform."

**Click through:**
1. Avg 1yr / 3yr / 5yr return cards at the top.
2. **Fund vs Benchmark — Excess Return (3-Year)** bar: emerald = outperformance,
   rose = underperformance (never red+green side by side).
3. **Risk–Return Scatter — Sharpe vs Sortino**: bubble size = AUM, colour =
   3yr return. Hover a bubble → fund name, fund house, Sharpe, Sortino, 3yr
   return.
4. **Ranked Fund Table — Top 15 by 3-Year Return**: sortable/styled dataframe
   with ₹ formatting.

**Demo move:** Hover one scatter bubble to show the custom tooltip; point out
the colour legend (emerald vs rose).

---

### 2:30–3:30 — Fund Detail + drill-through (Page 3)

**Say:** "Page 3 is the drill-through target. From any page you can click an AMC,
category, or fund to land here with that fund pre-selected."

**Click through:**
1. From Performance vs Nifty, click a fund name in the ranked table (or use the
   Fund Detail selector) → page routes here, `selected_fund_amfi` set.
2. Breadcrumbs + back button show where you came from.
3. Metadata card: fund house, category, plan, benchmark, expense ratio, AUM.
4. **NAV history line** with benchmark overlay — solid = fund, dashed = NIFTY.
   Hover → date + NAV.
5. **Rolling returns bar** (3/6/12-month).
6. **Top-10 portfolio holdings** bar — stock name + weight.
7. Click **back** → return to previous page with filters intact.

**Demo move:** Show the back button preserving the sidebar slicers.

---

### 3:30–4:30 — Demographic Insights (Page 4)

**Say:** "Page 4 looks at who invests — states, transaction types, age groups,
KYC status. One takeaway per chart."

**Click through:**
1. KPI strip: total volume, transaction count, investor count, avg ticket.
2. **State volume top-10** bar — where the money comes from.
3. **Transaction type donut** — SIP vs Lump-sum vs Redemption split.
4. **Age group bar** — which life stages invest most.
5. **KYC donut** — Verified vs Pending.
6. **Transaction volume over time by type** — multi-series line chart.

**Demo move:** Change the Date Range slicer → all charts re-slice to the window.

---

### 4:30–5:30 — Theme + consistency + close

**Say:** "Notice the design system is identical on every page: same Plotly
template, same brand palette (royal blue #1D4ED8 primary, emerald #10B981 for
outperformance / accents, rose #E11D48 for negative only), same custom tooltips
with units (₹ Crore, %, pp). That's the Power BI feel — but in pure Python,
version-controlled, and testable."

**Click through:**
- Quickly flip all 4 pages to show consistent colours, fonts, hover style.
- Mention `st.cache_data` / `st.cache_resource` keep slicer changes instant.
- Mention tests: `pytest tests/` — 13 checks pass (9 metric + 4 AppTest).

**Close:** "That's the Bluestock MF Analytics Streamlit dashboard — 4 pages,
live slicers, drill-through, custom tooltips, fintech theme, fully tested."

---

## Demo Q&A (anticipated)

| Question | Answer |
|---|---|
| "Where does the data live?" | `bluestock_mf.db` in the repo root — SQLite star schema, read-only access. |
| "Is it reconciled with the notebooks?" | Yes — `metrics.py` defines each KPI once; `assert_kpis_match()` checks against `data/processed/scheme_performance.csv` in tests. |
| "Can I deploy this?" | Yes — Streamlit Community Cloud, main file `streamlit_app/streamlit_app.py`, requirements `streamlit_app/requirements.txt`. No secrets needed. |
| "What about the Day 5 HTML dashboard?" | Still in `dashboard/dashboard.html` (unchanged). This Streamlit app is the capstone extension B2 alternative. |
| "Any gaps vs Power BI?" | Choropleth map and sunburst weren't replicated; state bar + holdings bar cover the same insights. |
