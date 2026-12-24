"""Shared Plotly theme and colour palette for the Bluestock MF Analytics Streamlit app.

All charts in every page use the same :func:`plotly_template` so the app reads as
one consistent design system, matching the Day 5 Power BI-style dashboard.
"""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

# ---------------------------------------------------------------------------
# Brand palette (Fintech blue + emerald)
# ---------------------------------------------------------------------------
NAVY = "#0B2545"        # text and headers
ROYAL_BLUE = "#1D4ED8"  # main series
EMERALD = "#10B981"     # accents and outperformance
SLATE = "#64748B"       # benchmark / secondary
ROSE = "#E11D48"        # negative values only
BACKGROUND = "#F8FAFC"  # app background
CARD_BG = "#FFFFFF"     # card / plot background

# Semantic colours derived from the palette
OUTPERFORM = EMERALD
UNDERPERFORM = ROSE
NEUTRAL = SLATE

# Discrete colour sequence for categorical charts
CATEGORICAL = [ROYAL_BLUE, EMERALD, NAVY, SLATE, "#8B5CF6", "#06B6D4", "#F59E0B", "#EF4444"]

# Sequential / diverging scales
SEQUENTIAL_BLUE = "Blues"
SEQUENTIAL_EMERALD = "Greens"
DIVERGING = "RdYlGn"

PLOTLY_TEMPLATE_NAME = "bluestock"


def plotly_template() -> go.layout.Template:
    """Return a Plotly layout template using the Bluestock brand palette."""
    return go.layout.Template(
        layout=go.Layout(
            font=dict(family="sans-serif", size=12, color=NAVY),
            title=dict(font=dict(size=16, color=NAVY), x=0.02, xanchor="left"),
            plot_bgcolor=CARD_BG,
            paper_bgcolor=CARD_BG,
            xaxis=dict(
                showgrid=True,
                gridcolor="#E2E8F0",
                zeroline=False,
                tickfont=dict(size=11, color=SLATE),
                title_font=dict(size=13, color=NAVY),
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="#E2E8F0",
                zeroline=False,
                tickfont=dict(size=11, color=SLATE),
                title_font=dict(size=13, color=NAVY),
            ),
            legend=dict(
                font=dict(size=11, color=NAVY),
                bgcolor="rgba(255,255,255,0.6)",
                bordercolor="#E2E8F0",
                borderwidth=1,
            ),
            margin=dict(l=60, r=20, t=60, b=50),
            hovermode="closest",
            colorway=CATEGORICAL,
        )
    )


def register_template() -> None:
    """Register the Bluestock template as the default for this process."""
    pio.templates[PLOTLY_TEMPLATE_NAME] = plotly_template()
    pio.templates.default = PLOTLY_TEMPLATE_NAME


# Call once at import time
register_template()


def colour_for_delta(value: float) -> str:
    """Return EMERALD for non-negative deltas, ROSE for negative."""
    return EMERALD if value >= 0 else ROSE


def currency_inr(value: float, decimals: int = 0) -> str:
    """Format a value as Indian Rupees with lakhs/crores where appropriate."""
    if abs(value) >= 1e7:
        return f"₹{value/1e7:,.{decimals}f} Cr"
    if abs(value) >= 1e5:
        return f"₹{value/1e5:,.{decimals}f} L"
    return f"₹{value:,.{decimals}f}"
