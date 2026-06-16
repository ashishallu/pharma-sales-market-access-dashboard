"""
CMS Medicare Part D - Data Download Script
==========================================
Downloads Medicare Part D Prescribers by Provider and Drug dataset.
Run this locally — CMS public data, no API key needed.

Data source:
  https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug

Years available: 2013–2022 (use 2019–2022 for recency)
"""

import os
import requests
import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# CMS Part D Prescribers by Provider and Drug — direct CSV download URLs
# These are stable public links from data.cms.gov
DOWNLOAD_URLS = {
    "2022": "https://data.cms.gov/sites/default/files/2023-06/MUP_DPR_RY23_P04_V10_DY22_PROV.csv",
    "2021": "https://data.cms.gov/sites/default/files/2022-12/MUP_DPR_RY22_P04_V10_DY21_PROV.csv",
    "2020": "https://data.cms.gov/sites/default/files/2022-07/MUP_DPR_RY21_P04_V10_DY20_PROV.csv",
    "2019": "https://data.cms.gov/sites/default/files/2021-08/MUP_DPR_RY20_P04_V10_DY19_PROV.csv",
}

# Alternatively, use the CMS API endpoint (more reliable, paginated)
API_BASE = "https://data.cms.gov/data-api/v1/dataset/a7b53210-e2e4-49e2-9bd4-5c3b484b4cd7/data"


def download_via_api(year: str, limit: int = 500000) -> pd.DataFrame:
    """
    Fetch Part D data via CMS REST API for a given year.
    Uses pagination to pull large datasets.
    
    CMS Dataset ID for Part D Prescribers by Provider and Drug:
      - 2022: a7b53210-e2e4-49e2-9bd4-5c3b484b4cd7 (update per year on CMS site)
    
    Find dataset IDs at: https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers
    """
    print(f"[INFO] Fetching {year} data via CMS API...")
    
    all_records = []
    offset = 0
    page_size = 5000
    
    while len(all_records) < limit:
        params = {
            "size": page_size,
            "offset": offset,
            "keyword": "",
        }
        r = requests.get(API_BASE, params=params, timeout=30)
        if r.status_code != 200:
            print(f"[WARN] API returned {r.status_code} at offset {offset}")
            break
        
        batch = r.json()
        if not batch:
            break
        
        all_records.extend(batch)
        offset += page_size
        print(f"  Fetched {len(all_records)} records...", end="\r")
    
    print(f"\n[INFO] Total records fetched: {len(all_records)}")
    return pd.DataFrame(all_records)


def download_csv(year: str) -> pd.DataFrame:
    """Download full CSV for a year (large files, ~500MB each)."""
    url = DOWNLOAD_URLS.get(year)
    if not url:
        raise ValueError(f"No URL configured for year {year}")
    
    out_path = RAW_DIR / f"partd_{year}.csv"
    if out_path.exists():
        print(f"[INFO] {out_path.name} already exists, loading...")
        return pd.read_csv(out_path, low_memory=False)
    
    print(f"[INFO] Downloading {year} data from CMS...")
    r = requests.get(url, stream=True, timeout=60)
    r.raise_for_status()
    
    with open(out_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            f.write(chunk)
    
    print(f"[INFO] Saved to {out_path}")
    return pd.read_csv(out_path, low_memory=False)


if __name__ == "__main__":
    print("=== CMS Medicare Part D Data Downloader ===")
    print("\nRECOMMENDED: Download the 'Medicare Part D Prescribers by Provider and Drug' CSV")
    print("directly from: https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug\n")
    print("Place downloaded CSV files in: data/raw/")
    print("Naming: partd_2022.csv, partd_2021.csv, etc.\n")
    print("Then run: python scripts/preprocess.py")
