"""Bluestock MF Analytics — Streamlit app (Capstone Extension B2).

Four-page interactive analytics app that mirrors the Day 5 Power BI-style
dashboard. Slicers in the sidebar apply to every page; drill-through lets a
reviewer click from a fund into its detail page.

Run:
    streamlit run streamlit_app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure sibling modules (filters, charts, theme, pages/*) importable under
# both `streamlit run` and AppTest.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

# Page modules
from filters import render_sidebar, render_active_filters
from pages import overview, performance, fund_detail, demographics

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Bluestock MF Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session-state defaults
# ---------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state["page"] = "Overview"
if "selected_fund_amfi" not in st.session_state:
    st.session_state["selected_fund_amfi"] = None

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div style="background:#0B2545;color:#FFFFFF;padding:1rem 1.5rem;margin-bottom:1rem;
                border-radius:6px;box-shadow:0 2px 4px rgba(0,0,0,0.1);">
      <div style="display:flex;align-items:center;gap:0.75rem;">
        <span style="font-size:1.5rem;font-weight:700;letter-spacing:0.5px;">BLUESTOCK FINTECH</span>
        <span style="font-size:0.85rem;color:#C9D6E4;">MF Analytics Platform · Streamlit App</span>
        <span style="margin-left:auto;font-size:0.8rem;color:#9FB3C8;">Capstone Extension B2</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar slicers (apply to all pages)
# ---------------------------------------------------------------------------
filters = render_sidebar()

# ---------------------------------------------------------------------------
# Top navigation (page switcher) — mirrors dashboard nav
# ---------------------------------------------------------------------------
nav_cols = st.columns(4)
page_labels = ["Overview", "Performance vs Nifty", "Fund Detail", "Demographic Insights"]
page_icons = ["📊", "📈", "🔍", "👥"]
for i, label in enumerate(page_labels):
    with nav_cols[i]:
        if st.button(
            f"{page_icons[i]} {label}",
            width="stretch",
            type="primary" if st.session_state["page"] == label else "secondary",
            key=f"nav_{label}",
        ):
            st.session_state["page"] = label
            # Reset drill-through when switching away from Fund Detail
            if label != "Fund Detail":
                st.session_state["selected_fund_amfi"] = None
            st.rerun()

st.divider()

# ---------------------------------------------------------------------------
# Active filter chips (shown on every page)
# ---------------------------------------------------------------------------
render_active_filters(filters)

# ---------------------------------------------------------------------------
# Route to the active page
# ---------------------------------------------------------------------------
active_page = st.session_state["page"]

if active_page == "Overview":
    overview.render(filters)

elif active_page == "Performance vs Nifty":
    performance.render(filters)

elif active_page == "Fund Detail":
    fund_detail.render(
        filters,
        selected_fund_amfi=st.session_state["selected_fund_amfi"],
    )

elif active_page == "Demographic Insights":
    demographics.render(filters)
