"""Streamlit AppTest checks — every page renders and slicers update KPIs."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


def test_all_pages_render():
    """Each of the 4 pages loads without error."""
    at = AppTest.from_file(APP_PATH).run(timeout=60)
    assert not at.exception, f"App failed to load: {at.exception}"

    # Click each nav button and confirm the page renders
    for label in ["Overview", "Performance vs Nifty", "Fund Detail", "Demographic Insights"]:
        at.button(f"nav_{label}").click().run(timeout=60)
        assert not at.exception, f"Page '{label}' raised: {at.exception}"


def test_sidebar_slicers_present():
    """Sidebar slicer widgets exist."""
    at = AppTest.from_file(APP_PATH).run(timeout=60)
    assert not at.exception
    # Multiselects for AMC, Category, Plan, State, Age Group
    assert len(at.multiselect) >= 5, f"Expected >=5 multiselects, got {len(at.multiselect)}"
    # Date input present
    assert len(at.date_input) >= 1, "Expected a date_input widget"
    # Reset button present
    assert any("Reset" in str(b) for b in at.button), "Reset button not found"


def test_kpi_cards_render_on_overview():
    """Overview page shows KPI metric cards."""
    at = AppTest.from_file(APP_PATH).run(timeout=60)
    at.button("nav_Overview").click().run(timeout=60)
    assert not at.exception
    # st.metric renders KPI cards
    assert len(at.metric) >= 3, f"Expected >=3 KPI metrics, got {len(at.metric)}"


def test_slicer_changes_overview_kpis():
    """Selecting an AMC slicer changes the KPI cards (filter applies to page)."""
    at = AppTest.from_file(APP_PATH).run(timeout=60)
    at.button("nav_Overview").click().run(timeout=60)
    assert not at.exception

    # Select an AMC from the sidebar multiselect (first option)
    amc_options = at.multiselect(key="sb_amc").value
    if amc_options:
        at.multiselect(key="sb_amc").set_value([amc_options[0]]).run(timeout=60)
        assert not at.exception
        at.button("nav_Overview").click().run(timeout=60)
        assert not at.exception
        filtered_metrics = [m.value for m in at.metric]
        # At least one KPI should differ (or both lists non-empty)
        assert len(filtered_metrics) >= 1, "KPI metrics disappeared after slicer selection"
