"""
Build Day 5 Dashboard — Bluestock MF Analytics Platform.
Industry-grade interactive HTML dashboard with 4 pages:
  1. Market Overview
  2. Fund Performance & Risk
  3. Investor Demographics
  4. Portfolio Holdings

Run: C:/ProgramData/anaconda3/python build_day5_dashboard.py
"""
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio
from pathlib import Path

# ---------------------------------------------------------------------------
# Brand palette
# ---------------------------------------------------------------------------
NAVY = "#1f4e79"
EMERALD = "#2e8b57"
ORANGE = "#c55a11"
SLATE = "#5a5a5a"
PALETTE = [NAVY, EMERALD, ORANGE, SLATE, "#6a5acd", "#20b2aa", "#ff6b6b"]

pio.templates.default = "plotly_white"

REPO_ROOT = Path(r"c:/Users/Ajay/Desktop/coding/BLUESTOCK INTERN")
DATA_DIR = REPO_ROOT / "data/processed"
DASH_DIR = REPO_ROOT / "dashboard"
DASH_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
nav = pd.read_csv(DATA_DIR / "nav_history.csv", parse_dates=["date"])
fund_master = pd.read_csv(DATA_DIR / "fund_master.csv")
perf = pd.read_csv(DATA_DIR / "scheme_performance.csv")
benchmark = pd.read_csv(DATA_DIR / "benchmark_indices.csv", parse_dates=["date"])
txn = pd.read_csv(DATA_DIR / "investor_transactions.csv", parse_dates=["transaction_date"])
portfolio = pd.read_csv(DATA_DIR / "portfolio_holdings.csv")
aum = pd.read_csv(DATA_DIR / "aum_by_fund_house.csv", parse_dates=["date"])
sip = pd.read_csv(DATA_DIR / "monthly_sip_inflows.csv", parse_dates=["month"])
cat_inflow = pd.read_csv(DATA_DIR / "category_inflows.csv", parse_dates=["month"])
folio = pd.read_csv(DATA_DIR / "industry_folio_count.csv", parse_dates=["month"])

# perf already has scheme_name, fund_house, category, expense_ratio_pct — use directly

# ---------------------------------------------------------------------------
# Helper: KPI card HTML
# ---------------------------------------------------------------------------
def kpi_card(title, value, subtitle="", color=NAVY):
    return f"""
    <div class="kpi-card" style="border-top: 4px solid {color};">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-subtitle">{subtitle}</div>
    </div>
    """

# ---------------------------------------------------------------------------
# PAGE 1 — MARKET OVERVIEW
# ---------------------------------------------------------------------------

# AUM trend by fund house (latest date)
aum_latest = aum[aum["date"] == aum["date"].max()].sort_values("aum_crore", ascending=True)
fig_aum_trend = make_subplots(rows=1, cols=1)
fig_aum_trend.add_trace(go.Bar(
    x=aum_latest["aum_crore"],
    y=aum_latest["fund_house"],
    orientation="h",
    marker_color=NAVY,
    text=[f"₹{v:,.0f} Cr" for v in aum_latest["aum_crore"]],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>AUM: ₹%{x:,.0f} Cr<extra></extra>"
))
fig_aum_trend.update_layout(
    title="AUM by Fund House (Latest)",
    xaxis_title="AUM (₹ Crore)",
    yaxis_title="Fund House",
    height=400,
    margin=dict(l=150, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# SIP inflows trend
fig_sip = go.Figure()
fig_sip.add_trace(go.Scatter(
    x=sip["month"],
    y=sip["sip_inflow_crore"],
    mode="lines+markers",
    line=dict(color=EMERALD, width=3),
    marker=dict(size=6),
    name="SIP Inflow",
    hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr<extra></extra>"
))
fig_sip.update_layout(
    title="Monthly SIP Inflows Trend",
    xaxis_title="Month",
    yaxis_title="SIP Inflow (₹ Crore)",
    height=350,
    margin=dict(l=60, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)
fig_sip.update_xaxes(tickangle=45)

# Category inflows (latest month)
cat_latest = cat_inflow[cat_inflow["month"] == cat_inflow["month"].max()].sort_values("net_inflow_crore", ascending=True)
fig_cat = go.Figure(go.Bar(
    x=cat_latest["net_inflow_crore"],
    y=cat_latest["category"],
    orientation="h",
    marker_color=ORANGE,
    text=[f"₹{v:,.0f} Cr" for v in cat_latest["net_inflow_crore"]],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>₹%{x:,.0f} Cr<extra></extra>"
))
fig_cat.update_layout(
    title=f"Category Net Inflows ({cat_latest['month'].iloc[0].strftime('%b %Y')})",
    xaxis_title="Net Inflow (₹ Crore)",
    yaxis_title="Category",
    height=400,
    margin=dict(l=150, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Market KPIs
total_aum = aum_latest["aum_crore"].sum()
total_sip = sip["sip_inflow_crore"].iloc[-1]
sip_yoy = sip["yoy_growth_pct"].dropna().iloc[-1] if sip["yoy_growth_pct"].dropna().size > 0 else 0
total_folios = folio["total_folios_crore"].iloc[-1]

# Forecast trend (simple projection of SIP)
last_month = sip["month"].iloc[-1]
forecast_months = pd.date_range(start=last_month + pd.Timedelta(days=30), periods=6, freq="MS")
# Simple trend-based forecast
recent_growth = sip["sip_inflow_crore"].pct_change().dropna().tail(6).mean()
forecast_values = []
val = sip["sip_inflow_crore"].iloc[-1]
for _ in range(6):
    val = val * (1 + recent_growth)
    forecast_values.append(val)

fig_forecast = go.Figure()
fig_forecast.add_trace(go.Scatter(
    x=sip["month"].tail(12),
    y=sip["sip_inflow_crore"].tail(12),
    mode="lines+markers",
    line=dict(color=NAVY, width=3),
    name="Actual",
    hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr<extra></extra>"
))
fig_forecast.add_trace(go.Scatter(
    x=forecast_months,
    y=forecast_values,
    mode="lines+markers",
    line=dict(color=ORANGE, width=3, dash="dash"),
    name="Forecast",
    hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr (forecast)<extra></extra>"
))
fig_forecast.update_layout(
    title="SIP Inflow — Actual vs Forecast (6-month projection)",
    xaxis_title="Month",
    yaxis_title="SIP Inflow (₹ Crore)",
    height=350,
    margin=dict(l=60, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
fig_forecast.update_xaxes(tickangle=45)

# ---------------------------------------------------------------------------
# PAGE 2 — FUND PERFORMANCE & RISK
# ---------------------------------------------------------------------------

# Sharpe vs Sortino scatter
fig_sharpe_sortino = go.Figure()
fig_sharpe_sortino.add_trace(go.Scatter(
    x=perf["sortino_ratio"],
    y=perf["sharpe_ratio"],
    mode="markers+text",
    marker=dict(
        size=perf["aum_crore"] / perf["aum_crore"].max() * 30 + 10,
        color=perf["return_3yr_pct"],
        colorscale="Viridis",
        showscale=True,
        colorbar=dict(title="3yr Return %"),
        line=dict(width=1, color="white")
    ),
    text=perf["scheme_name"].str.split(" - ").str[0],
    textposition="top center",
    textfont=dict(size=8),
    hovertemplate="<b>%{text}</b><br>Sharpe: %{y:.2f}<br>Sortino: %{x:.2f}<br>3yr Return: %{marker.color:.1f}%<extra></extra>"
))
fig_sharpe_sortino.add_hline(y=0, line_dash="dash", line_color=SLATE)
fig_forecast_dummy = None
fig_sharpe_sortino.update_layout(
    title="Sharpe vs Sortino Ratio (bubble size = AUM)",
    xaxis_title="Sortino Ratio",
    yaxis_title="Sharpe Ratio",
    height=500,
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Top 10 funds by 3yr return
top10 = perf.nlargest(10, "return_3yr_pct").sort_values("return_3yr_pct")
fig_top10 = go.Figure(go.Bar(
    x=top10["return_3yr_pct"],
    y=top10["scheme_name"].str.split(" - ").str[0],
    orientation="h",
    marker_color=EMERALD,
    text=[f"{v:.1f}%" for v in top10["return_3yr_pct"]],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>3yr Return: %{x:.1f}%<extra></extra>"
))
fig_top10.update_layout(
    title="Top 10 Funds by 3-Year Return",
    xaxis_title="3-Year Return (%)",
    yaxis_title="Fund",
    height=450,
    margin=dict(l=200, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Risk metrics table (top 10 by Sharpe)
risk_top10 = perf.nlargest(10, "sharpe_ratio")[
    ["scheme_name", "fund_house", "return_3yr_pct", "sharpe_ratio", "sortino_ratio",
     "std_dev_ann_pct", "max_drawdown_pct", "expense_ratio_pct"]
].round(2)

# ---------------------------------------------------------------------------
# PAGE 3 — INVESTOR DEMOGRAPHICS
# ---------------------------------------------------------------------------

# Transactions by state (choropleth-like bar)
state_txn = txn.groupby("state")["amount_inr"].sum().sort_values(ascending=False)
fig_state = go.Figure(go.Bar(
    x=state_txn.values,
    y=state_txn.index,
    orientation="h",
    marker_color=NAVY,
    text=[f"₹{v/1e7:,.1f} Cr" for v in state_txn.values],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>"
))
fig_state.update_layout(
    title="Transaction Volume by State",
    xaxis_title="Amount (₹)",
    yaxis_title="State",
    height=400,
    margin=dict(l=120, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Transaction type pie
type_mix = txn["transaction_type"].value_counts()
fig_type = go.Figure(go.Pie(
    labels=type_mix.index,
    values=type_mix.values,
    hole=0.4,
    marker=dict(colors=[NAVY, EMERALD, ORANGE], line=dict(color="white", width=2)),
    textinfo="label+percent",
    hovertemplate="<b>%{label}</b><br>%{value} transactions (%{percent})<extra></extra>"
))
fig_type.update_layout(
    title="Transaction Type Mix",
    height=350,
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
)

# Age group distribution
age_mix = txn["age_group"].value_counts().reindex(["18-25", "26-35", "36-45", "46-55", "56+"])
fig_age = go.Figure(go.Bar(
    x=age_mix.index,
    y=age_mix.values,
    marker_color=ORANGE,
    text=age_mix.values,
    textposition="outside",
    hovertemplate="<b>%{x}</b><br>%{y} transactions<extra></extra>"
))
fig_age.update_layout(
    title="Investors by Age Group",
    xaxis_title="Age Group",
    yaxis_title="Transaction Count",
    height=350,
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# KYC status
kyc_mix = txn["kyc_status"].value_counts()
fig_kyc = go.Figure(go.Pie(
    labels=kyc_mix.index,
    values=kyc_mix.values,
    hole=0.4,
    marker=dict(colors=[EMERALD, ORANGE], line=dict(color="white", width=2)),
    textinfo="label+percent",
    hovertemplate="<b>%{label}</b><br>%{value} (%{percent})<extra></extra>"
))
fig_kyc.update_layout(
    title="KYC Status",
    height=350,
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
)

# ---------------------------------------------------------------------------
# PAGE 4 — PORTFOLIO HOLDINGS
# ---------------------------------------------------------------------------

# Sector allocation (sunburst-like: sector -> stock)
latest_portfolio_date = portfolio["portfolio_date"].max()
port_latest = portfolio[portfolio["portfolio_date"] == latest_portfolio_date]
sector_wt = port_latest.groupby("sector")["weight_pct"].sum().reset_index().sort_values("weight_pct", ascending=False)

fig_sector = go.Figure(go.Bar(
    x=sector_wt["weight_pct"],
    y=sector_wt["sector"],
    orientation="h",
    marker_color=EMERALD,
    text=[f"{v:.1f}%" for v in sector_wt["weight_pct"]],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>%{x:.1f}% weight<extra></extra>"
))
fig_sector.update_layout(
    title=f"Portfolio Sector Allocation ({pd.to_datetime(latest_portfolio_date).strftime('%b %Y')})",
    xaxis_title="Total Weight (%)",
    yaxis_title="Sector",
    height=450,
    margin=dict(l=150, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Top 15 holdings by weight (sunburst)
top15_holdings = port_latest.nlargest(15, "weight_pct")
fig_holdings = go.Figure(go.Bar(
    x=top15_holdings["weight_pct"],
    y=top15_holdings["stock_name"].str.split(" Ltd").str[0] + " (" + top15_holdings["stock_symbol"] + ")",
    orientation="h",
    marker_color=NAVY,
    text=[f"{v:.1f}%" for v in top15_holdings["weight_pct"]],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>Weight: %{x:.1f}%<extra></extra>"
))
fig_holdings.update_layout(
    title="Top 15 Portfolio Holdings by Weight",
    xaxis_title="Weight (%)",
    yaxis_title="Stock",
    height=500,
    margin=dict(l=220, r=40, t=60, b=40),
    font=dict(family="DejaVu Sans", size=10),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Fund-wise sector sunburst data
fig_sunburst = go.Figure(go.Sunburst(
    labels=port_latest["sector"].tolist() + port_latest["stock_symbol"].tolist(),
    parents=[""] * len(port_latest["sector"].unique()) + port_latest["sector"].tolist(),
    values=port_latest.groupby("sector")["weight_pct"].sum().reindex(port_latest["sector"]).fillna(0).tolist() + port_latest["weight_pct"].tolist(),
    branchvalues="total",
    marker=dict(colors=PALETTE * 10, line=dict(color="white", width=1)),
    hovertemplate="<b>%{label}</b><br>Weight: %{value:.1f}%<extra></extra>"
))
fig_sunburst.update_layout(
    title="Portfolio Sunburst — Sector → Stock",
    height=500,
    font=dict(family="DejaVu Sans", size=11),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# ---------------------------------------------------------------------------
# Assemble HTML dashboard
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
* { box-sizing: border-box; }
body {
    font-family: 'Inter', 'DejaVu Sans', sans-serif;
    margin: 0;
    background: #f4f6f8;
    color: #222;
}
.app-header {
    background: linear-gradient(135deg, #1f4e79 0%, #2e8b57 100%);
    color: white;
    padding: 1.5rem 2rem;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}
.app-header h1 { margin: 0; font-size: 1.75rem; font-weight: 700; letter-spacing: -0.5px; }
.app-header p { margin: 0.25rem 0 0; opacity: 0.9; font-size: 0.95rem; }
.nav {
    background: #fff;
    border-bottom: 1px solid #e1e4e8;
    padding: 0.5rem 2rem;
    display: flex;
    gap: 1rem;
    overflow-x: auto;
}
.nav button {
    background: transparent;
    border: none;
    padding: 0.5rem 1rem;
    font-size: 0.9rem;
    font-weight: 600;
    color: #1f4e79;
    cursor: pointer;
    border-bottom: 3px solid transparent;
    white-space: nowrap;
}
.nav button.active { border-bottom: 3px solid #c55a11; color: #c55a11; }
.nav button:hover { background: #f0f4f8; border-radius: 4px; }
.page { display: none; padding: 2rem; }
.page.active { display: block; }
.kpi-row { display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
.kpi-card {
    flex: 1;
    min-width: 180px;
    background: #fff;
    border-radius: 8px;
    padding: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    border-top: 4px solid #1f4e79;
}
.kpi-title { font-size: 0.8rem; color: #666; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.25rem; }
.kpi-value { font-size: 1.75rem; font-weight: 700; color: #1f4e79; margin-bottom: 0.25rem; }
.kpi-subtitle { font-size: 0.75rem; color: #888; }
.chart-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(450px, 1fr)); gap: 1.5rem; margin-bottom: 2rem; }
.chart-card { background: #fff; border-radius: 8px; padding: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.08); }
.chart-card h3 { margin: 0 0 0.75rem; font-size: 1rem; color: #1f4e79; border-bottom: 2px solid #f0f4f8; padding-bottom: 0.5rem; }
.table-wrap { overflow-x: auto; background: #fff; border-radius: 8px; padding: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.08); margin-bottom: 2rem; }
table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
th { background: #1f4e79; color: white; padding: 0.6rem; text-align: left; font-weight: 600; }
td { padding: 0.5rem 0.6rem; border-bottom: 1px solid #e1e4e8; }
tr:nth-child(even) { background: #f8fafb; }
tr:hover { background: #eef4f8; }
.section-title { font-size: 1.5rem; font-weight: 700; color: #1f4e79; margin: 0 0 1rem; display: flex; align-items: center; gap: 0.5rem; }
.section-title .icon { font-size: 1.25rem; }
.footer { margin-top: 3rem; padding: 1.5rem 2rem; border-top: 1px solid #e1e4e8; color: #666; font-size: 0.8rem; text-align: center; }
</style>
"""

def plot_div(fig):
    return pio.to_html(fig, full_html=False, include_plotlyjs="cdn")

# Build page HTML
def page(title, icon, content):
    return f"""
    <div class="page" id="{title.lower().replace(' ', '-')}">
        <div class="section-title"><span class="icon">{icon}</span>{title}</div>
        {content}
    </div>
    """

# Page 1: Market Overview
p1_kpis = f"""
<div class="kpi-row">
    {kpi_card("Total AUM", f"₹{total_aum/1e5:,.1f} L Cr", "All fund houses", NAVY)}
    {kpi_card("Monthly SIP Inflow", f"₹{total_sip:,.0f} Cr", "Latest month", EMERALD)}
    {kpi_card("SIP YoY Growth", f"{sip_yoy:.1f}%", "Year over year", ORANGE)}
    {kpi_card("Total Folios", f"{total_folios:.1f} Cr", "Investor accounts", SLATE)}
</div>
"""
p1_content = p1_kpis + f"""
<div class="chart-grid">
    <div class="chart-card">{plot_div(fig_aum_trend)}</div>
    <div class="chart-card">{plot_div(fig_cat)}</div>
    <div class="chart-card" style="grid-column: span 2;">{plot_div(fig_sip)}</div>
    <div class="chart-card" style="grid-column: span 2;">{plot_div(fig_forecast)}</div>
</div>
"""

# Page 2: Fund Performance & Risk
risk_html = risk_top10.to_html(index=False, classes="", border=0)
p2_content = f"""
<div class="chart-grid">
    <div class="chart-card" style="grid-column: span 2;">{plot_div(fig_sharpe_sortino)}</div>
    <div class="chart-card">{plot_div(fig_top10)}</div>
</div>
<div class="table-wrap">
    <h3 style="margin-top:0;">Top 10 Funds by Sharpe Ratio — Risk Metrics</h3>
    {risk_html}
</div>
"""

# Page 3: Investor Demographics
p3_content = f"""
<div class="chart-grid">
    <div class="chart-card">{plot_div(fig_state)}</div>
    <div class="chart-card">{plot_div(fig_type)}</div>
    <div class="chart-card">{plot_div(fig_age)}</div>
    <div class="chart-card">{plot_div(fig_kyc)}</div>
</div>
"""

# Page 4: Portfolio Holdings
p4_content = f"""
<div class="chart-grid">
    <div class="chart-card">{plot_div(fig_sector)}</div>
    <div class="chart-card">{plot_div(fig_holdings)}</div>
    <div class="chart-card" style="grid-column: span 2;">{plot_div(fig_sunburst)}</div>
</div>
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bluestock MF Analytics — Day 5 Dashboard</title>
{CSS}
</head>
<body>
<div class="app-header">
    <h1>Bluestock MF Analytics Platform</h1>
    <p>Day 5 — Interactive Investment Dashboard • Mutual Fund Performance & Risk Analytics</p>
</div>
<div class="nav">
    <button class="nav-btn active" onclick="showPage('market-overview')">📊 Market Overview</button>
    <button class="nav-btn" onclick="showPage('fund-performance-risk')">📈 Fund Performance & Risk</button>
    <button class="nav-btn" onclick="showPage('investor-demographics')">👥 Investor Demographics</button>
    <button class="nav-btn" onclick="showPage('portfolio-holdings')">💼 Portfolio Holdings</button>
</div>
{page("Market Overview", "📊", p1_content)}
{page("Fund Performance & Risk", "📈", p2_content)}
{page("Investor Demographics", "👥", p3_content)}
{page("Portfolio Holdings", "💼", p4_content)}
<div class="footer">
    Bluestock Fintech — MF Analytics Platform • Day 5 Dashboard • Data as of {nav['date'].max().date()} •
    Built with Plotly + Python
</div>
<script>
function showPage(id) {{
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    event.target.classList.add('active');
}}
// Initialize first page
document.getElementById('market-overview').classList.add('active');
</script>
</body>
</html>"""

out_path = DASH_DIR / "dashboard.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Dashboard written: {out_path}")
print(f"Pages: Market Overview, Fund Performance & Risk, Investor Demographics, Portfolio Holdings")
print(f"Charts: AUM by fund house, Category inflows, SIP trend, Forecast, Sharpe vs Sortino, Top 10 return,")
print(f"        State volume, Transaction type pie, Age group, KYC pie, Sector allocation, Top 15 holdings, Sunburst")