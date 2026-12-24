# Mapping — Day 5 HTML Dashboard → Streamlit App

Purpose: visual-by-visual mapping from the Day 5 Power BI-style dashboard
(`dashboard/dashboard.html`, committed as `9988607`) to each Streamlit page, plus
known gaps and how the demo handles them.

Source dashboard pages:
1. Market Overview
2. Fund Performance & Risk
3. Investor Demographics
4. Portfolio Holdings

Streamlit pages:
1. Overview
2. Performance vs Nifty
3. Fund Detail (drill-through target)
4. Demographic Insights

---

## Visual-by-visual mapping

| Day 5 dashboard visual | Streamlit equivalent | Page | Notes |
|---|---|---|---|
| KPI band — Total AUM, Monthly SIP, SIP YoY, Folios, Scheme count | 5 KPI cards (`st.metric`) | Overview | Same metric definitions from `metrics.py`; reconciled vs CSVs |
| SIP inflow trend line | `line_chart` (SIP inflow over months) | Overview | Custom tooltip: month + ₹ Crore |
| Category mix bar | `bar_horizontal` (category → AUM / count) | Overview | Colour = royal blue #1D4ED8 |
| Top AMCs bar | `bar_vertical` / `bar_horizontal` (fund house → AUM) | Overview | Top 10 by AUM |
| Folios trend | `line_chart` (total folios, last 12 months) | Overview | |
| SIP actual vs 6-month forecast | `line_actual_vs_forecast` | Overview | Solid actual + dashed forecast |
| Returns by horizon (1yr/3yr/5yr) | 3 `st.metric` cards (avg return) | Performance vs Nifty | Mean across filtered funds |
| Fund vs benchmark excess return (3yr) | `bar_horizontal` (excess return, ±pp) | Performance vs Nifty | Emerald = outperform, rose = underperform |
| Sharpe vs Sortino scatter | `scatter_risk_return` bubble chart | Performance vs Nifty | Size = AUM, colour = 3yr return, custom hover |
| Ranked fund table (top 15) | `st.dataframe` with column config | Performance vs Nifty | Number formatting, hide index |
| Fund selector + metadata card | Selectbox + `st.metric` card grid | Fund Detail | Drill-through via `selected_fund_amfi` |
| NAV history + benchmark overlay | `line_chart` dual series | Fund Detail | Custom tooltip: date + NAV |
| Rolling returns bar | `rolling_returns_bar` | Fund Detail | Rolling 3/6/12-month returns |
| Top-10 portfolio holdings | `bar_horizontal` (stock → weight) | Fund Detail | Per-selected-fund holdings |
| State volume top-10 | `bar_vertical` (state → transaction volume) | Demographic Insights | |
| Transaction type donut | `donut` | Demographic Insights | SIP vs Lump-sum vs Redemption |
| Age group bar | `bar_vertical` (age group → count) | Demographic Insights | |
| KYC status donut | `donut` | Demographic Insights | Verified vs Pending |
| Transaction volume over time by type | `line_chart` multi-series | Demographic Insights | One line per transaction type |

---

## Slicers (new capability not in Day 5 HTML)

The Day 5 HTML dashboard is a static file with no live filtering. The Streamlit
app adds a **sidebar slicer panel** applying to all 4 pages:

| Slicer | Type | Options source | Applies to |
|---|---|---|---|
| AMC / Fund House | multiselect | `dim_fund.fund_house` | All pages (performance/fund detail filtered) |
| Category | multiselect | `dim_fund.category` | All pages |
| Plan | multiselect | `dim_fund.plan` (Direct/Regular) | All pages |
| Investor State | multiselect | `fact_transactions.state` | Demographics page |
| Age Group | multiselect | `fact_transactions.age_group` | Demographics page |
| Date Range | start → end date | `dim_date` + transaction dates | All pages |

Plus a **Reset button** (clears all in one click) and an **active-filter chip
bar** at the top of each page showing the current selection.

---

## Drill-through (new capability)

- **Day 5 HTML:** no click-through — static visuals only.
- **Streamlit:** clicking an AMC / category / fund writes
  `st.session_state["selected_fund_amfi"]` and routes to the Fund Detail page,
  which pre-selects that fund and shows a breadcrumb + back button to return.

---

## Known gaps vs Day 5 HTML dashboard

| Gap | Detail | Demo workaround |
|---|---|---|
| Choropleth map (state-wise AUM) | Day 5 had a Plotly choropleth of India states | Not replicated in Streamlit; state volume bar chart covers the same insight |
| Sunburst (sector → stock) | Day 5 had a portfolio sunburst | Not replicated; top-10 holdings bar covers the top names |
| KPI "delta" sparklines | Day 5 showed small sparkline deltas on KPI cards | `st.metric` help text + trend charts on each page |
| Animated transitions | Day 5 had CSS/JS page transitions | Streamlit native rerun; instant but no animation |
| Dark mode toggle | `.streamlit/config.toml` fixes light theme | Brand requires light theme for print-friendly decks; toggle can be added later |

None of these gaps block the demo — every Day 5 KPI and insight is preserved or
improved in the Streamlit equivalent.
