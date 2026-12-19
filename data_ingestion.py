"""
Day 1 - Data Ingestion
======================
Loads all 10 mutual fund CSV datasets from data/raw, prints .shape / .dtypes /
.head() for each, flags anomalies, and writes cleaned copies to data/processed.

Datasets (10 CSVs):
  1. fund_master.csv
  2. nav_history.csv
  3. aum_by_fund_house.csv
  4. monthly_sip_inflows.csv
  5. category_inflows.csv
  6. industry_folio_count.csv
  7. scheme_performance.csv
  8. portfolio_holdings.csv
  9. investor_transactions.csv
  10. benchmark_indices.csv
"""
from pathlib import Path
import pandas as pd

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------#
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

DATASETS = [

    "fund_master.csv",
     "nav_history.csv",
     "aum_by_fund_house.csv",
    "monthly_sip_inflows.csv",
    "category_inflows.csv",
    "industry_folio_count.csv",
    "scheme_performance.csv",
    "portfolio_holdings.csv",
    "investor_transactions.csv",
    "benchmark_indices.csv",
]

ANOMALY_NOTES: list[str] = []
DATA_QUALITY: list[str] = []


def load_and_inspect(filename: str) -> pd.DataFrame:
    """Load a CSV, print shape/dtypes/head, record anomalies, return df."""
    path = RAW_DIR / filename
    df = pd.read_csv(path)

    print(f"\n{'=' * 80}\n{filename}\n{'=' * 80}")
    print(f"Shape (rows, cols): {df.shape}")
    print("\n--- dtypes ---")
    print(df.dtypes)
    print("\n--- head() ---")
    print(df.head())

    # ---- anomaly checks --------------------------------------------------- #
    
    nulls = df.isnull().sum()
    total_nulls = int(nulls.sum())
    dupes = int(df.duplicated().sum())

    if total_nulls:
        ANOMALY_NOTES.append(
            f"{filename}: {total_nulls} null value(s) across columns: "
            + ", ".join(f"{c}({int(n)})" for c, n in nulls[nulls > 0].items())
        )
    if dupes:
        ANOMALY_NOTES.append(f"{filename}: {dupes} duplicate row(s)")

    print(f"\n--- anomaly summary ---\nnulls: {total_nulls} | duplicate rows: {dupes}")
    return df


def main() -> None:
    frames: dict[str, pd.DataFrame] = {}

    for name in DATASETS:
        frames[name] = load_and_inspect(name)
        # Persist a cleaned copy to data/processed (same content for Day 1).
        out = PROCESSED_DIR / name
        frames[name].to_csv(out, index=False)
        print(f"Saved cleaned copy -> {out}")

    # ------------------------------------------------------------------ #
    # Fund master exploration + AMFI code validation (Day 1 deliverables)
    # ------------------------------------------------------------------ #
    fm = frames["fund_master.csv"]
    nh = frames["nav_history.csv"]

    print("\n" + "=" * 80)
    print("FUND MASTER EXPLORATION")
    print("=" * 80)
    print(f"Unique fund houses ({fm['fund_house'].nunique()}):")
    print("  " + ", ".join(sorted(fm["fund_house"].unique())))
    print(f"\nUnique categories ({fm['category'].nunique()}):")
    print("  " + ", ".join(sorted(fm["category"].unique())))
    print(f"\nUnique sub-categories ({fm['sub_category'].nunique()}):")
    print("  " + ", ".join(sorted(fm["sub_category"].unique())))
    print(f"\nUnique risk grades ({fm['risk_category'].nunique()}):")
    print("  " + ", ".join(sorted(fm["risk_category"].unique())))
    print(f"\nUnique plan types ({fm['plan'].nunique()}):")
    print("  " + ", ".join(sorted(fm["plan"].unique())))
    print(f"\nUnique benchmarks ({fm['benchmark'].nunique()}):")
    print("  " + ", ".join(sorted(fm["benchmark"].unique())))
    print("\nAMFI scheme code structure (sample codes):")
    print("  " + ", ".join(str(c) for c in fm["amfi_code"].head(10).tolist()))
    print("  (6-digit numeric AMFI codes issued by AMFI India; each maps 1:1 to a scheme)")

    master_codes = set(fm["amfi_code"].astype(int))
    nav_codes = set(nh["amfi_code"].astype(int))
    missing_in_nav = sorted(master_codes - nav_codes)
    extra_in_nav = sorted(nav_codes - master_codes)

    print("\n" + "=" * 80)
    print("AMFI CODE VALIDATION (fund_master vs nav_history)")
    print("=" * 80)
    print(f"fund_master codes : {len(master_codes)}")
    print(f"nav_history codes : {len(nav_codes)}")
    print(f"Codes in master but missing from nav_history: {len(missing_in_nav)}")
    print(f"Codes in nav_history but not in master     : {len(extra_in_nav)}")

    if missing_in_nav:
        DATA_QUALITY.append(
            f"{len(missing_in_nav)} fund_master AMFI code(s) missing from nav_history: "
            + ", ".join(map(str, missing_in_nav[:10]))
            + (" ..." if len(missing_in_nav) > 10 else "")
        )
    if extra_in_nav:
        DATA_QUALITY.append(
            f"{len(extra_in_nav)} nav_history AMFI code(s) not present in fund_master: "
            + ", ".join(map(str, extra_in_nav[:10]))
            + (" ..." if len(extra_in_nav) > 10 else "")
        )

    print("\n" + "=" * 80)
    print("DATA QUALITY SUMMARY")
    print("=" * 80)
    all_notes = ANOMALY_NOTES + DATA_QUALITY
    if all_notes:
        for note in all_notes:
            print(f"- {note}")
    else:
        print("No data quality issues detected across the 10 datasets.")
    print(f"\nTotal datasets loaded: {len(frames)}")


if __name__ == "__main__":
    main()
