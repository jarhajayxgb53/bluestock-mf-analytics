"""
Day 1 - Live NAV Fetch
======================
Fetches live NAV data from mfapi.in (https://api.mfapi.in/mf/<scheme_code>).

Schemes fetched:
  - HDFC Top 100 Direct  : 125497 (full history + saved as raw CSV)
  - SBI Bluechip         : 119551
  - ICICI Bluechip       : 120503
  - Nippon Large Cap     : 118632
  - Axis Bluechip        : 119092
  - Kotak Bluechip       : 120841

The parsed JSON response for HDFC Top 100 Direct is saved to
data/raw/live_nav_hdfc_top100_direct.csv.
"""

import json
from pathlib import Path

import requests
import pandas as pd

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

# scheme_code -> friendly label
SCHEMES = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}

BASE_URL = "https://api.mfapi.in/mf/{code}"


def fetch_nav(scheme_code: int) -> dict | None:
    """Fetch and parse live NAV JSON for a scheme code. Returns None on failure."""
    url = BASE_URL.format(code=scheme_code)
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:  # network / JSON errors
        print(f"[ERROR] Failed to fetch scheme {scheme_code}: {exc}")
        return None


def nav_dataframe(data: dict) -> pd.DataFrame:
    """Convert the mfapi.in 'data' array into a tidy DataFrame."""
    records = data.get("data", [])
    df = pd.DataFrame(records)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.sort_values("date").reset_index(drop=True)
    return df


def main() -> None:
    print("Fetching live NAV from mfapi.in ...\n")

    for code, label in SCHEMES.items():
        data = fetch_nav(code)
        if data is None:
            continue

        meta = data.get("meta", {})
        df = nav_dataframe(data)

        scheme_name = meta.get("scheme_name", "Unknown")
        fund_house = meta.get("fund_house", "Unknown")
        latest_nav = df["nav"].iloc[-1] if not df.empty else None
        latest_date = df["date"].iloc[-1] if not df.empty else None

        print(f"[{code}] {label}")
        print(f"        Scheme : {scheme_name}")
        print(f"        House  : {fund_house}")
        print(f"        Records: {len(df)}")
        print(f"        Latest NAV: {latest_nav} as of {latest_date.date() if pd.notna(latest_date) else 'N/A'}")
        print()

    # Save the HDFC Top 100 Direct full history as a raw CSV.
    hdfc_data = fetch_nav(125497)
    if hdfc_data is not None:
        hdfc_df = nav_dataframe(hdfc_data)
        out_path = RAW_DIR / "live_nav_hdfc_top100_direct.csv"
        hdfc_df.to_csv(out_path, index=False)
        print(f"Saved HDFC Top 100 Direct live NAV history -> {out_path} ({len(hdfc_df)} rows)")


if __name__ == "__main__":
    main()
