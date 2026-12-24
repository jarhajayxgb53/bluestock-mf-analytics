"""
Build Day 5 Dashboard — Bluestock MF Analytics Platform.
Industry-grade Power BI–style interactive HTML dashboard with 4 pages:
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
# Brand palette — Power BI professional theme
# ---------------------------------------------------------------------------
NAVY = "#1f4e79"
EMERALD = "#2e8b57"
ORANGE = "#c55a11"
SLATE = "#5a5a5a"
LIGHT_BG = "#f4f6f8"
CARD_BG = "#ffffff"
ACCENT = "#c55a11"
TEXT_DARK = "#22303c"
TEXT_MUTED = "#6b7a87"
PALETTE = [NAVY, EMERALD, ORANGE, SLATE, "#6a5acd", "#20b2aa", "#ff6b6b", "#9b5de5"]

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

# ---------------------------------------------------------------------------
# KPI helper
# ---------------------------------------------------------------------------
def kpi_card(title, value, subtitle="", color=NAVY, trend=None, trend_color=None):
    trend_html = ""
    if trend is not None:
        arrow = "▲" if trend >= 0 else "▼"
        tc = trend_color or (EMERALD if trend >= 0 else ORANGE)
        trend_html = f'<div class="kpi-trend" style="color:{tc};">{arrow} {abs(trend):.1f}% vs prev</div>'
    return f"""
    <div class="kpi-card" style="border-top: 4px solid {color};">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-subtitle">{subtitle}</div>
        {trend_html}
    </div>
    """

# ---------------------------------------------------------------------------
# Chart styling helper — Power BI consistent look
# ---------------------------------------------------------------------------
def pb_layout(fig, title, height=360, margin=None):
    if margin is None:
        margin = dict(l=60, r=20, t=60, b=50)
    fig.update_layout(
        title=dict(text=title, x=0.02, xanchor="left", font=dict(size=13, color=TEXT_DARK, family="Segoe UI, DejaVu Sans, sans-serif", weight="bold")),
        font=dict(family="Segoe UI, DejaVu Sans, sans-serif", size=10, color=TEXT_DARK),
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=height,
        margin=margin,
        showlegend=False,
        xaxis=dict(showgrid=True, gridcolor="#eef2f5", zeroline=False, tickfont=dict(size=9)),
        yaxis=dict(showgrid=True, gridcolor="#eef2f5", zeroline=False, tickfont=dict(size=9)),
    )
    return fig

# ---------------------------------------------------------------------------
# PAGE 1 DATA — MARKET OVERVIEW
# ---------------------------------------------------------------------------
aum_latest = aum[aum["date"] == aum["date"].max()].sort_values("aum_crore", ascending=True)
total_aum = aum_latest["aum_crore"].sum()
total_aum_prev = aum[aum["date"] == aum["date"].sort_values().unique()[-2]]["aum_crore"].sum() if len(aum["date"].unique()) > 1 else total_aum
aum_growth = (total_aum - total_aum_prev) / total_aum_prev * 100

# AUM by fund house — horizontal bar
fig_aum = go.Figure()
fig_aum.add_trace(go.Bar(
    x=aum_latest["aum_crore"],
    y=aum_latest["fund_house"],
    orientation="h",
    marker=dict(color=NAVY, line=dict(width=0)),
    text=[f"₹{v/1e5:,.1f} L Cr" for v in aum_latest["aum_crore"]],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{y}</b><br>AUM: ₹%{x:,.0f} Cr<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_aum, "AUM by Fund House (Latest)", height=320, margin=dict(l=120, r=80, t=50, b=40))
fig_aum.update_xaxes(title="AUM (₹ Crore)", tickformat=",")
fig_aum.update_yaxes(autorange="reversed", categoryorder="total ascending")

# Category net inflows — latest month
cat_latest = cat_inflow[cat_inflow["month"] == cat_inflow["month"].max()].sort_values("net_inflow_crore", ascending=True)
fig_cat = go.Figure()
fig_cat.add_trace(go.Bar(
    x=cat_latest["net_inflow_crore"],
    y=cat_latest["category"],
    orientation="h",
    marker=dict(color=EMERALD, line=dict(width=0)),
    text=[f"₹{v:,.0f} Cr" for v in cat_latest["net_inflow_crore"]],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{y}</b><br>₹%{x:,.0f} Cr<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_cat, f"Category Net Inflows — {cat_latest['month'].iloc[0].strftime('%b %Y')}", height=320, margin=dict(l=120, r=80, t=50, b=40))
fig_cat.update_xaxes(title="Net Inflow (₹ Crore)", tickformat=",")
fig_cat.update_yaxes(autorange="reversed", categoryorder="total ascending")

# SIP trend — line
fig_sip = go.Figure()
fig_sip.add_trace(go.Scatter(
    x=sip["month"],
    y=sip["sip_inflow_crore"],
    mode="lines+markers",
    line=dict(color=EMERALD, width=3),
    marker=dict(size=5, color=EMERALD, line=dict(width=1, color="white")),
    name="SIP Inflow",
    hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr<extra></extra>",
))
pb_layout(fig_sip, "Monthly SIP Inflow Trend", height=260, margin=dict(l=50, r=20, t=50, b=50))
fig_sip.update_xaxes(tickformat="%b %y", tickangle=0)
fig_sip.update_yaxes(tickformat=",")

# Forecast
last_month = sip["month"].iloc[-1]
forecast_months = pd.date_range(start=last_month + pd.Timedelta(days=30), periods=6, freq="MS")
recent_growth = sip["sip_inflow_crore"].pct_change().dropna().tail(6).mean()
forecast_values = []
val = sip["sip_inflow_crore"].iloc[-1]
for _ in range(6):
    val = val * (1 + recent_growth)
    forecast_values.append(val)

fig_forecast = go.Figure()
fig_forecast.add_trace(go.Scatter(
    x=sip["month"].tail(10),
    y=sip["sip_inflow_crore"].tail(10),
    mode="lines+markers",
    line=dict(color=NAVY, width=3),
    marker=dict(size=5),
    name="Actual",
    hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr<extra></extra>",
))
fig_forecast.add_trace(go.Scatter(
    x=forecast_months,
    y=forecast_values,
    mode="lines+markers",
    line=dict(color=ORANGE, width=3, dash="dash"),
    marker=dict(size=5, symbol="diamond"),
    name="Forecast",
    hovertemplate="<b>%{x|%b %Y}</b><br>₹%{y:,.0f} Cr (forecast)<extra></extra>",
))
pb_layout(fig_forecast, "SIP Inflow — Actual vs 6-Month Forecast", height=260, margin=dict(l=50, r=20, t=50, b=50))
fig_forecast.update_xaxes(tickformat="%b %y", tickangle=0)
fig_forecast.update_yaxes(tickformat=",")
fig_forecast.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=9)))

# Folios trend
fig_folio = go.Figure()
fig_folio.add_trace(go.Scatter(
    x=folio["month"],
    y=folio["total_folios_crore"],
    mode="lines+markers",
    line=dict(color=NAVY, width=3),
    marker=dict(size=5, color=NAVY),
    name="Total Folios",
    hovertemplate="<b>%{x|%b %Y}</b><br>%{y:.1f} Cr folios<extra></extra>",
))
pb_layout(fig_folio, "Total Investor Folios Trend", height=260, margin=dict(l=50, r=20, t=50, b=50))
fig_folio.update_xaxes(tickformat="%b %y", tickangle=0)
fig_folio.update_yaxes(tickformat=".1f")

# KPI values
total_sip = sip["sip_inflow_crore"].iloc[-1]
sip_yoy = sip["yoy_growth_pct"].dropna().iloc[-1] if sip["yoy_growth_pct"].dropna().size > 0 else 0
total_folios = folio["total_folios_crore"].iloc[-1]
num_schemes = fund_master["amfi_code"].nunique()

# ---------------------------------------------------------------------------
# PAGE 2 DATA — FUND PERFORMANCE & RISK
# ---------------------------------------------------------------------------
# Sharpe vs Sortino scatter
fig_sharpe = go.Figure()
fig_sharpe.add_trace(go.Scatter(
    x=perf["sortino_ratio"],
    y=perf["sharpe_ratio"],
    mode="markers",
    marker=dict(
        size=(perf["aum_crore"] / perf["aum_crore"].max()) * 25 + 8,
        color=perf["return_3yr_pct"],
        colorscale="Viridis",
        showscale=True,
        colorbar=dict(title="3yr Return %", tickfont=dict(size=8)),
        line=dict(width=1, color="white"),
        opacity=0.85,
    ),
    customdata=perf[["scheme_name", "fund_house", "aum_crore", "return_3yr_pct"]].values,
    hovertemplate="<b>%{customdata[0]}</b><br>" +
                  "Fund House: %{customdata[1]}<br>" +
                  "Sharpe: %{y:.2f}<br>" +
                  "Sortino: %{x:.2f}<br>" +
                  "3yr Return: %{customdata[3]:.1f}%<br>" +
                  "AUM: ₹%{customdata[2]:,.0f} Cr<extra></extra>",
))
fig_sharpe.add_hline(y=0, line_dash="dash", line_color=SLATE, line_width=1)
fig_sharpe.add_vline(x=0, line_dash="dash", line_color=SLATE, line_width=1)
pb_layout(fig_sharpe, "Sharpe vs Sortino — Risk-Adjusted Return (bubble = AUM)", height=420, margin=dict(l=60, r=80, t=50, b=50))
fig_sharpe.update_xaxes(title="Sortino Ratio")
fig_sharpe.update_yaxes(title="Sharpe Ratio")

# Top 10 by 3yr return
top10_ret = perf.nlargest(10, "return_3yr_pct").sort_values("return_3yr_pct")
fig_top10 = go.Figure()
fig_top10.add_trace(go.Bar(
    x=top10_ret["return_3yr_pct"],
    y=top10_ret["scheme_name"].str.split(" - ").str[0],
    orientation="h",
    marker=dict(color=EMERALD, line=dict(width=0)),
    text=[f"{v:.1f}%" for v in top10_ret["return_3yr_pct"]],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{y}</b><br>3yr Return: %{x:.1f}%<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_top10, "Top 10 Funds — 3-Year Return", height=320, margin=dict(l=180, r=80, t=50, b=40))
fig_top10.update_xaxes(title="3-Year Return (%)", tickformat=".1f")
fig_top10.update_yaxes(autorange="reversed", categoryorder="total ascending")

# Risk metrics table
risk_cols = ["scheme_name", "fund_house", "return_3yr_pct", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct", "expense_ratio_pct"]
risk_df = perf.nlargest(10, "sharpe_ratio")[risk_cols].round(2)
risk_df.columns = ["Scheme", "Fund House", "3yr Return %", "Sharpe", "Sortino", "Std Dev %", "Max DD %", "Expense %"]

# ---------------------------------------------------------------------------
# PAGE 3 DATA — INVESTOR DEMOGRAPHICS
# ---------------------------------------------------------------------------
state_txn = txn.groupby("state")["amount_inr"].sum().sort_values(ascending=True).tail(10)
fig_state = go.Figure()
fig_state.add_trace(go.Bar(
    x=state_txn.values,
    y=state_txn.index,
    orientation="h",
    marker=dict(color=NAVY, line=dict(width=0)),
    text=[f"₹{v/1e7:,.1f} Cr" for v in state_txn.values],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_state, "Top 10 States — Transaction Volume", height=320, margin=dict(l=100, r=80, t=50, b=40))
fig_state.update_xaxes(title="Amount (₹)", tickformat=",")
fig_state.update_yaxes(autorange="reversed", categoryorder="total ascending")

# Transaction type donut
type_mix = txn["transaction_type"].value_counts()
fig_type = go.Figure(go.Pie(
    labels=type_mix.index,
    values=type_mix.values,
    hole=0.55,
    marker=dict(colors=[NAVY, EMERALD, ORANGE], line=dict(color="white", width=2)),
    textinfo="label+percent",
    textfont=dict(size=10),
    hovertemplate="<b>%{label}</b><br>%{value:,} transactions (%{percent})<extra></extra>",
    sort=False,
))
fig_type.update_layout(
    title=dict(text="Transaction Type Mix", x=0.5, xanchor="center", font=dict(size=13, color=TEXT_DARK, weight="bold")),
    font=dict(family="Segoe UI, DejaVu Sans, sans-serif", size=10, color=TEXT_DARK),
    height=300,
    margin=dict(l=20, r=20, t=50, b=20),
    showlegend=True,
    legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5, font=dict(size=9)),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# Age group
age_order = ["18-25", "26-35", "36-45", "46-55", "56+"]
age_mix = txn["age_group"].value_counts().reindex(age_order).fillna(0)
fig_age = go.Figure()
fig_age.add_trace(go.Bar(
    x=age_mix.index,
    y=age_mix.values,
    marker=dict(color=ORANGE, line=dict(width=0)),
    text=[f"{int(v):,}" for v in age_mix.values],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{x}</b><br>%{y:,} transactions<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_age, "Investors by Age Group", height=300, margin=dict(l=50, r=20, t=50, b=50))
fig_age.update_xaxes(title="Age Group")
fig_age.update_yaxes(title="Transactions", tickformat=",")

# KYC status
kyc_mix = txn["kyc_status"].value_counts()
fig_kyc = go.Figure(go.Pie(
    labels=kyc_mix.index,
    values=kyc_mix.values,
    hole=0.55,
    marker=dict(colors=[EMERALD, ORANGE], line=dict(color="white", width=2)),
    textinfo="label+percent",
    textfont=dict(size=10),
    hovertemplate="<b>%{label}</b><br>%{value:,} (%{percent})<extra></extra>",
    sort=False,
))
fig_kyc.update_layout(
    title=dict(text="KYC Status", x=0.5, xanchor="center", font=dict(size=13, color=TEXT_DARK, weight="bold")),
    font=dict(family="Segoe UI, DejaVu Sans, sans-serif", size=10, color=TEXT_DARK),
    height=300,
    margin=dict(l=20, r=20, t=50, b=20),
    showlegend=True,
    legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5, font=dict(size=9)),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# ---------------------------------------------------------------------------
# PAGE 4 DATA — PORTFOLIO HOLDINGS
# ---------------------------------------------------------------------------
latest_portfolio_date = portfolio["portfolio_date"].max()
port_latest = portfolio[portfolio["portfolio_date"] == latest_portfolio_date]
sector_wt = port_latest.groupby("sector")["weight_pct"].sum().reset_index().sort_values("weight_pct", ascending=True)

fig_sector = go.Figure()
fig_sector.add_trace(go.Bar(
    x=sector_wt["weight_pct"],
    y=sector_wt["sector"],
    orientation="h",
    marker=dict(color=EMERALD, line=dict(width=0)),
    text=[f"{v:.1f}%" for v in sector_wt["weight_pct"]],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{y}</b><br>%{x:.1f}% weight<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_sector, f"Sector Allocation — {pd.to_datetime(latest_portfolio_date).strftime('%b %Y')}", height=340, margin=dict(l=120, r=80, t=50, b=40))
fig_sector.update_xaxes(title="Total Weight (%)", tickformat=".1f")
fig_sector.update_yaxes(autorange="reversed", categoryorder="total ascending")

# Top 15 holdings
top15 = port_latest.nlargest(15, "weight_pct").sort_values("weight_pct")
top15_labels = top15["stock_name"].str.split(" Ltd").str[0] + " (" + top15["stock_symbol"] + ")"
fig_holdings = go.Figure()
fig_holdings.add_trace(go.Bar(
    x=top15["weight_pct"],
    y=top15_labels,
    orientation="h",
    marker=dict(color=NAVY, line=dict(width=0)),
    text=[f"{v:.1f}%" for v in top15["weight_pct"]],
    textposition="outside",
    textfont=dict(size=9, color=TEXT_DARK),
    hovertemplate="<b>%{y}</b><br>Weight: %{x:.1f}%<extra></extra>",
    cliponaxis=False,
))
pb_layout(fig_holdings, "Top 15 Holdings by Weight", height=380, margin=dict(l=150, r=80, t=50, b=40))
fig_holdings.update_xaxes(title="Weight (%)", tickformat=".1f")
fig_holdings.update_yaxes(autorange="reversed", categoryorder="total ascending")

# Sunburst
unique_sectors = port_latest["sector"].unique()
sun_labels = []
sun_parents = []
sun_values = []
for sec in unique_sectors:
    sec_wt = port_latest[port_latest["sector"] == sec]["weight_pct"].sum()
    sun_labels.append(sec)
    sun_parents.append("")
    sun_values.append(sec_wt)
    sec_stocks = port_latest[port_latest["sector"] == sec]
    sun_labels.extend(sec_stocks["stock_symbol"].tolist())
    sun_parents.extend([sec] * len(sec_stocks))
    sun_values.extend(sec_stocks["weight_pct"].tolist())

fig_sunburst = go.Figure(go.Sunburst(
    labels=sun_labels,
    parents=sun_parents,
    values=sun_values,
    branchvalues="total",
    marker=dict(colors=PALETTE, line=dict(color="white", width=1)),
    hovertemplate="<b>%{label}</b><br>Weight: %{value:.1f}%<extra></extra>",
    maxdepth=2,
))
fig_sunburst.update_layout(
    title=dict(text="Portfolio Sunburst — Sector → Stock", x=0.5, xanchor="center", font=dict(size=13, color=TEXT_DARK, weight="bold")),
    font=dict(family="Segoe UI, DejaVu Sans, sans-serif", size=10, color=TEXT_DARK),
    height=420,
    margin=dict(l=10, r=10, t=50, b=10),
    plot_bgcolor="white",
    paper_bgcolor="white",
)

# ---------------------------------------------------------------------------
# HTML assembly — Power BI style
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@300;400;600;700&display=swap');
* { box-sizing: border-box; }
body {
    font-family: 'Segoe UI', 'DejaVu Sans', sans-serif;
    margin: 0;
    background: #f2f2f2;
    color: #22303c;
}
.app-header {
    background: #1f4e79;
    color: #fff;
    padding: 1.1rem 1.6rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.15);
}
.app-header .brand-row { display: flex; align-items: center; gap: 0.75rem; }
.app-header .logo { font-size: 1.5rem; font-weight: 700; letter-spacing: 0.5px; }
.app-header .subtitle { font-size: 0.85rem; color: #c9d6e4; margin-top: 0.15rem; }
.app-header .meta { margin-left: auto; font-size: 0.8rem; color: #9fb3c8; text-align: right; }
.nav {
    background: #2e8b57;
    padding: 0.45rem 1.6rem;
    display: flex;
    gap: 0.5rem;
    overflow-x: auto;
    box-shadow: 0 1px 2px rgba(0,0,0,0.1);
}
.nav button {
    background: transparent;
    border: none;
    color: #e8f3ec;
    padding: 0.55rem 1.1rem;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
    border-bottom: 3px solid transparent;
    white-space: nowrap;
    transition: all 0.2s;
}
.nav button.active {
    color: #ffffff;
    border-bottom: 3px solid #c55a11;
    background: rgba(255,255,255,0.08);
    border-radius: 4px 4px 0 0;
}
.nav button:hover:not(.active) { background: rgba(255,255,255,0.12); color: #fff; }
.filters {
    background: #fff;
    border-bottom: 1px solid #d9dee5;
    padding: 0.6rem 1.6rem;
    display: flex;
    gap: 1rem;
    align-items: center;
    flex-wrap: wrap;
}
.filter-chip {
    display: flex; align-items: center; gap: 0.5rem;
    font-size: 0.8rem; color: #556;
    background: #f7f9fb; border: 1px solid #dfe6ec; border-radius: 16px;
    padding: 0.25rem 0.75rem;
}
.filter-chip select { border: none; background: transparent; font-size: 0.8rem; color: #1f4e79; font-weight: 600; cursor: pointer; }
.page { display: none; padding: 1.1rem 1.6rem 2rem; }
.page.active { display: block; }
.kpi-row { display: flex; gap: 0.75rem; margin-bottom: 1.1rem; flex-wrap: wrap; }
.kpi-card {
    flex: 1;
    min-width: 150px;
    background: #fff;
    border-radius: 6px;
    padding: 0.85rem 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    border-top: 4px solid #1f4e79;
}
.kpi-title { font-size: 0.72rem; color: #8a97a3; text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 0.3rem; font-weight: 600; }
.kpi-value { font-size: 1.5rem; font-weight: 700; color: #1f4e79; line-height: 1.2; margin-bottom: 0.15rem; }
.kpi-subtitle { font-size: 0.7rem; color: #b9c6cf; }
.kpi-trend { font-size: 0.72rem; font-weight: 600; margin-top: 0.2rem; }
.chart-grid { display: grid; gap: 1rem; margin-bottom: 1.5rem; }
.chart-card { background: #fff; border-radius: 6px; border: 1px solid #e3e8ee; padding: 0.75rem; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.chart-card .card-title { font-size: 0.85rem; font-weight: 700; color: #1f4e79; margin: 0 0 0.5rem; padding-bottom: 0.3rem; border-bottom: 1px solid #f0f3f6; }
.grid-2 { grid-template-columns: repeat(2, 1fr); }
.grid-3 { grid-template-columns: repeat(3, 1fr); }
.grid-4 { grid-template-columns: repeat(4, 1fr); }
.span-2 { grid-column: span 2; }
.span-3 { grid-column: span 3; }
.span-4 { grid-column: span 4; }
.table-wrap { background: #fff; border: 1px solid #e3e8ee; border-radius: 6px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
th { background: #1f4e79; color: #fff; padding: 0.55rem 0.7rem; text-align: left; font-weight: 600; font-size: 0.8rem; }
td { padding: 0.5rem 0.7rem; border-bottom: 1px solid #f0f3f6; }
tr:nth-child(even) { background: #f9fafb; }
tr:hover { background: #eef4f8; }
.section-title { font-size: 1.15rem; font-weight: 700; color: #1f4e79; margin: 0 0 0.75rem; display: flex; align-items: center; gap: 0.5rem; }
.section-title .icon { font-size: 1.1rem; }
.footer {
    margin-top: 2rem;
    padding: 1rem 1.6rem;
    border-top: 1px solid #d9dee5;
    color: #8a97a3;
    font-size: 0.75rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.badge {
    display: inline-block; background: #c55a11; color: #fff; font-size: 0.7rem;
    font-weight: 700; padding: 0.1rem 0.5rem; border-radius: 10px; margin-left: 0.5rem;
}
@media (max-width: 900px) {
    .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
    .span-2, .span-3, .span-4 { grid-column: span 1; }
    .kpi-row { flex-direction: column; }
    .nav { padding-left: 0.75rem; padding-right: 0.75rem; }
    .filters { padding-left: 0.75rem; padding-right: 0.75rem; }
    .page { padding-left: 0.75rem; padding-right: 0.75rem; }
}
</style>
"""

def plot_div(fig):
    return pio.to_html(fig, full_html=False, include_plotlyjs="cdn")

def page(page_id, title, icon, content):
    return f"""
    <div class="page" id="{page_id}">
        <div class="section-title"><span class="icon">{icon}</span>{title}</div>
        {content}
    </div>
    """

# ===========================================================================
# PAGE 1 — MARKET OVERVIEW
# ===========================================================================
p1_kpis = f"""
<div class="kpi-row">
    {kpi_card("Total AUM", f"₹{total_aum/1e5:,.1f} L Cr", "All fund houses", NAVY, aum_growth)}
    {kpi_card("Monthly SIP Inflow", f"₹{total_sip:,.0f} Cr", "Latest month", EMERALD, sip_yoy)}
    {kpi_card("SIP YoY Growth", f"{sip_yoy:.1f}%", "Year over year", ORANGE)}
    {kpi_card("Total Folios", f"{total_folios:.1f} Cr", "Investor accounts", SLATE)}
    {kpi_card("Schemes Tracked", f"{num_schemes}", "Across fund houses", NAVY)}
</div>
"""
p1_content = p1_kpis + f"""
<div class="chart-grid grid-4">
    <div class="chart-card span-2"><div class="card-title">AUM by Fund House (Latest)</div>{plot_div(fig_aum)}</div>
    <div class="chart-card span-2"><div class="card-title">Category Net Inflows</div>{plot_div(fig_cat)}</div>
    <div class="chart-card"><div class="card-title">SIP Inflow Trend</div>{plot_div(fig_sip)}</div>
    <div class="chart-card"><div class="card-title">Investor Folios</div>{plot_div(fig_folio)}</div>
</div>
<div class="chart-grid">
    <div class="chart-card span-2"><div class="card-title">SIP — Actual vs 6-Month Forecast</div>{plot_div(fig_forecast)}</div>
</div>
"""

# ===========================================================================
# PAGE 2 — FUND PERFORMANCE & RISK
# ===========================================================================
risk_html = risk_df.to_html(index=False, classes="", border=0)
p2_content = f"""
<div class="chart-grid grid-2">
    <div class="chart-card span-2"><div class="card-title">Sharpe vs Sortino — Risk-Adjusted Return</div>{plot_div(fig_sharpe)}</div>
    <div class="chart-card"><div class="card-title">Top 10 Funds — 3-Year Return</div>{plot_div(fig_top10)}</div>
</div>
<div class="table-wrap">
    <div style="padding:0.6rem 0.9rem; border-bottom:1px solid #f0f3f6;">
        <div class="section-title" style="margin:0;"><span class="icon">📋</span>Top 10 Funds by Sharpe Ratio — Risk Metrics</div>
    </div>
    {risk_html}
</div>
"""

# ===========================================================================
# PAGE 3 — INVESTOR DEMOGRAPHICS
# ===========================================================================
p3_content = f"""
<div class="chart-grid grid-4">
    <div class="chart-card span-2"><div class="card-title">Top 10 States — Transaction Volume</div>{plot_div(fig_state)}</div>
    <div class="chart-card"><div class="card-title">Transaction Type Mix</div>{plot_div(fig_type)}</div>
    <div class="chart-card"><div class="card-title">Investors by Age Group</div>{plot_div(fig_age)}</div>
    <div class="chart-card"><div class="card-title">KYC Status</div>{plot_div(fig_kyc)}</div>
</div>
"""

# ===========================================================================
# PAGE 4 — PORTFOLIO HOLDINGS
# ===========================================================================
p4_content = f"""
<div class="chart-grid grid-3">
    <div class="chart-card span-2"><div class="card-title">Sector Allocation ({pd.to_datetime(latest_portfolio_date).strftime('%b %Y')})</div>{plot_div(fig_sector)}</div>
    <div class="chart-card"><div class="card-title">Top 15 Holdings by Weight</div>{plot_div(fig_holdings)}</div>
    <div class="chart-card span-3"><div class="card-title">Portfolio Sunburst — Sector → Stock</div>{plot_div(fig_sunburst)}</div>
</div>
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bluestock MF Analytics — Executive Dashboard</title>
{CSS}
</head>
<body>
<div class="app-header">
    <div class="brand-row">
        <div class="logo">BLUESTOCK FINTECH</div>
        <div>
            <div class="subtitle">MF Analytics Platform — Executive Dashboard</div>
            <div class="badge">Day 5 • Power BI Style</div>
        </div>
        <div class="meta">
            Data as of {nav['date'].max().date()}<br>
            40 Schemes • ₹{total_aum/1e5:,.1f} L Cr AUM
        </div>
    </div>
</div>
<div class="nav">
    <button class="nav-btn active" onclick="showPage('market-overview', this)">📊 Market Overview</button>
    <button class="nav-btn" onclick="showPage('fund-performance-risk', this)">📈 Fund Performance &amp; Risk</button>
    <button class="nav-btn" onclick="showPage('investor-demographics', this)">👥 Investor Demographics</button>
    <button class="nav-btn" onclick="showPage('portfolio-holdings', this)">💼 Portfolio Holdings</button>
</div>
<div class="filters">
    <div class="filter-chip"><span>As on:</span> <select><option>{nav['date'].max().date()}</option></select></div>
    <div class="filter-chip"><span>Category:</span> <select><option>All</option><option>Equity</option><option>Debt</option><option>Hybrid</option></select></div>
    <div class="filter-chip"><span>Plan:</span> <select><option>All</option><option>Regular</option><option>Direct</option></select></div>
    <div class="filter-chip" style="margin-left:auto; font-size:0.72rem; color:#8a97a3;">Last refreshed: Today</div>
</div>
{page("market-overview", "Market Overview", "📊", p1_content)}
{page("fund-performance-risk", "Fund Performance &amp; Risk", "📈", p2_content)}
{page("investor-demographics", "Investor Demographics", "👥", p3_content)}
{page("portfolio-holdings", "Portfolio Holdings", "💼", p4_content)}
<div class="footer">
    <span>Bluestock Fintech — MF Analytics Platform • Executive Dashboard</span>
    <span>Built with Python + Plotly • Not for distribution</span>
</div>
<script>
function showPage(id, btn) {{
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    if (btn) btn.classList.add('active');
    window.scrollTo(0, 0);
}}
document.getElementById('market-overview').classList.add('active');
</script>
</body>
</html>"""

out_path = DASH_DIR / "dashboard.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Dashboard written: {out_path}")
print("Pages: Market Overview, Fund Performance & Risk, Investor Demographics, Portfolio Holdings")
print("Style: Power BI–inspired (header band, green nav, KPI cards, filter chips, chart cards)")