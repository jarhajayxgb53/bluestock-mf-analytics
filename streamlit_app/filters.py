"""Sidebar slicers and active-filter state for the Bluestock MF Analytics app.

All slicers read their options from the data (never hard-coded) and apply to
every page. State lives in :mod:`streamlit.session_state` under keys prefixed
with ``sb_`` so a Reset button can clear them in one place.
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from data_loader import (
    list_age_groups,
    list_categories,
    list_fund_houses,
    list_plans,
    list_states,
    date_range_nav,
)

# Session-state key constants
K_AMC = "sb_amc"
K_CATEGORY = "sb_category"
K_PLAN = "sb_plan"
K_STATE = "sb_state"
K_AGE_GROUP = "sb_age_group"
K_DATE_START = "sb_date_start"
K_DATE_END = "sb_date_end"
K_RESET = "sb_reset_counter"


def _default(key: str, value: Any) -> Any:
    """Set a session-state default if not already present."""
    if key not in st.session_state:
        st.session_state[key] = value
    return st.session_state[key]


def render_sidebar() -> dict[str, Any]:
    """Render the full slicer sidebar and return the active filter values.

    Returns a dict with keys: fund_houses, categories, plans, states,
    age_groups, start_date, end_date.
    """
    min_date, max_date = date_range_nav()

    with st.sidebar:
        st.header("🔧 Slicers", divider="gray")
        st.caption("Filters apply to every page. Click **Reset** to clear all.")

        # ---- AMC (fund house) ----
        _default(K_AMC, [])
        amc_options = list_fund_houses()
        st.multiselect(
            "AMC / Fund House",
            options=amc_options,
            key=K_AMC,
            help="Filter all pages by fund house (AMC).",
        )

        # ---- Category ----
        _default(K_CATEGORY, [])
        cat_options = list_categories()
        st.multiselect(
            "Category",
            options=cat_options,
            key=K_CATEGORY,
            help="Filter by SEBI scheme category (e.g. Large Cap, Mid Cap).",
        )

        # ---- Plan ----
        _default(K_PLAN, [])
        plan_options = list_plans()
        st.multiselect(
            "Plan",
            options=plan_options,
            key=K_PLAN,
            help="Regular or Direct plan.",
        )

        # ---- State ----
        _default(K_STATE, [])
        state_options = list_states()
        st.multiselect(
            "Investor State",
            options=state_options,
            key=K_STATE,
            help="Filter transactions by investor state.",
        )

        # ---- Age group ----
        _default(K_AGE_GROUP, [])
        age_options = list_age_groups()
        st.multiselect(
            "Age Group",
            options=age_options,
            key=K_AGE_GROUP,
            help="Filter transactions by investor age group.",
        )

        # ---- Date range ----
        _default(K_DATE_START, min_date)
        _default(K_DATE_END, max_date)
        st.date_input(
            "Date Range",
            value=(st.session_state[K_DATE_START], st.session_state[K_DATE_END]),
            min_value=min_date,
            max_value=max_date,
            key=None,  # handled manually below to avoid tuple-state complexity
        )

        # Manual date handling so we can read start/end separately
        date_vals = st.session_state.get("date_input_widget", None)
        if date_vals is not None and len(date_vals) == 2:
            st.session_state[K_DATE_START] = str(date_vals[0])
            st.session_state[K_DATE_END] = str(date_vals[1])

        st.divider()

        # ---- Reset button ----
        if st.button("🔄 Reset All Filters", width="stretch", type="secondary"):
            st.session_state[K_AMC] = []
            st.session_state[K_CATEGORY] = []
            st.session_state[K_PLAN] = []
            st.session_state[K_STATE] = []
            st.session_state[K_AGE_GROUP] = []
            st.session_state[K_DATE_START] = min_date
            st.session_state[K_DATE_END] = max_date
            st.session_state[K_RESET] = st.session_state.get(K_RESET, 0) + 1
            st.rerun()

        st.divider()
        st.caption("Active filters are shown as chips at the top of each page.")

    return {
        "fund_houses": tuple(st.session_state[K_AMC]),
        "categories": tuple(st.session_state[K_CATEGORY]),
        "plans": tuple(st.session_state[K_PLAN]),
        "states": tuple(st.session_state[K_STATE]),
        "age_groups": tuple(st.session_state[K_AGE_GROUP]),
        "start_date": st.session_state[K_DATE_START],
        "end_date": st.session_state[K_DATE_END],
    }


def render_active_filters(filters: dict[str, Any]) -> None:
    """Render active-filter chips at the top of a page."""
    active = []
    if filters["fund_houses"]:
        active.append(f"AMC: {', '.join(filters['fund_houses'])}")
    if filters["categories"]:
        active.append(f"Category: {', '.join(filters['categories'])}")
    if filters["plans"]:
        active.append(f"Plan: {', '.join(filters['plans'])}")
    if filters["states"]:
        active.append(f"State: {', '.join(filters['states'])}")
    if filters["age_groups"]:
        active.append(f"Age: {', '.join(filters['age_groups'])}")
    if filters["start_date"] or filters["end_date"]:
        active.append(f"Date: {filters['start_date']} → {filters['end_date']}")

    if not active:
        return

    chips = "  ·  ".join(active)
    st.markdown(
        f"""
        <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:8px;
                    padding:0.5rem 0.9rem;margin-bottom:0.75rem;">
          <span style="font-size:0.8rem;color:#0B2545;font-weight:700;">Active filters:</span>
          <span style="font-size:0.85rem;color:#64748B;margin-left:0.4rem;">{chips}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(message: str = "No data matches the current filter selection.") -> None:
    """Show a friendly empty-state message when filters return no rows."""
    st.info(f"🔍 {message} Try broadening your slicer selection or use **Reset** in the sidebar.")
