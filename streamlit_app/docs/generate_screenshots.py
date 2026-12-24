"""Generate screenshots of all 4 Streamlit pages for the report/deck.

Starts the Streamlit app in a subprocess, then uses Playwright to click through
each page and save a full-page screenshot. Falls back gracefully if the app
is already running.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
APP_PATH = REPO_ROOT / "streamlit_app.py"
SCREENSHOT_DIR = REPO_ROOT / "docs" / "screenshots"

PAGES = [
    ("Overview", "nav_Overview", "01_overview.png"),
    ("Performance vs Nifty", "nav_Performance vs Nifty", "02_performance.png"),
    ("Fund Detail", "nav_Fund Detail", "03_fund_detail.png"),
    ("Demographic Insights", "nav_Demographic Insights", "04_demographics.png"),
]


def main() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    # Start Streamlit app
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(APP_PATH), "--server.headless", "true"],
        cwd=REPO_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        # Wait for app to be ready
        import urllib.request

        for _ in range(40):
            try:
                urllib.request.urlopen("http://localhost:8501", timeout=2)
                break
            except Exception:
                time.sleep(1)
        else:
            print("Streamlit app did not start in time")
            return

        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto("http://localhost:8501", wait_until="networkidle")
            page.wait_for_timeout(2000)  # let charts render

            for label, key, filename in PAGES:
                # Click nav button
                try:
                    page.click(f'button:has-text("{label}")', timeout=5000)
                except Exception:
                    # Try keyed button
                    page.click(f'[data-testid="stButton"]:has-text("{label}")', timeout=5000)
                page.wait_for_timeout(1500)  # let page render
                page.screenshot(path=SCREENSHOT_DIR / filename, full_page=True)
                print(f"Saved {SCREENSHOT_DIR / filename}")

            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)


if __name__ == "__main__":
    main()
