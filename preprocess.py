"""
CMS Medicare Part D — Preprocessing Pipeline
=============================================
Input:  data/raw/partd_YYYY.csv  (one per year)
Output: data/processed/partd_clean.csv  (used by both Streamlit and Power BI)

Key columns in CMS Part D Prescribers by Provider and Drug:
  Prscrbr_NPI         — Prescriber National Provider ID
  Prscrbr_Last_Org_Nm — Prescriber last name / org name
  Prscrbr_State_Abrvtn— Prescriber state abbreviation
  Prscrbr_Type        — Prescriber specialty type
  Brnd_Name           — Brand drug name
  Gnrc_Name           — Generic drug name
  Tot_Clms            — Total claims
  Tot_Day_Suply       — Total days supply
  Tot_Drug_Cst        — Total drug cost (USD)
  Tot_Benes           — Total beneficiaries
"""

import pandas as pd
import numpy as np
from pathlib import Path

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Columns to keep (rename to clean names after load)
KEEP_COLS = {
    "Prscrbr_NPI": "npi",
    "Prscrbr_Last_Org_Nm": "prescriber_name",
    "Prscrbr_State_Abrvtn": "state",
    "Prscrbr_Type": "specialty",
    "Brnd_Name": "brand_name",
    "Gnrc_Name": "generic_name",
    "Tot_Clms": "total_claims",
    "Tot_Day_Suply": "total_days_supply",
    "Tot_Drug_Cst": "total_drug_cost",
    "Tot_Benes": "total_beneficiaries",
}

# Drug categories mapping (top therapeutic areas in Medicare Part D)
DRUG_CATEGORIES = {
    # Cardiovascular
    "atorvastatin": "Cardiovascular", "rosuvastatin": "Cardiovascular",
    "lisinopril": "Cardiovascular", "amlodipine": "Cardiovascular",
    "metoprolol": "Cardiovascular", "carvedilol": "Cardiovascular",
    "losartan": "Cardiovascular", "furosemide": "Cardiovascular",
    "warfarin": "Cardiovascular", "apixaban": "Cardiovascular",
    "clopidogrel": "Cardiovascular", "digoxin": "Cardiovascular",
    # Diabetes
    "metformin": "Diabetes", "insulin": "Diabetes",
    "glipizide": "Diabetes", "sitagliptin": "Diabetes",
    "empagliflozin": "Diabetes", "liraglutide": "Diabetes",
    "dulaglutide": "Diabetes", "semaglutide": "Diabetes",
    # Oncology
    "tamoxifen": "Oncology", "letrozole": "Oncology",
    "imatinib": "Oncology", "erlotinib": "Oncology",
    "ibrutinib": "Oncology", "lenalidomide": "Oncology",
    # Mental Health
    "sertraline": "Mental Health", "escitalopram": "Mental Health",
    "quetiapine": "Mental Health", "aripiprazole": "Mental Health",
    "venlafaxine": "Mental Health", "bupropion": "Mental Health",
    "fluoxetine": "Mental Health", "duloxetine": "Mental Health",
    # Respiratory
    "albuterol": "Respiratory", "fluticasone": "Respiratory",
    "tiotropium": "Respiratory", "montelukast": "Respiratory",
    "budesonide": "Respiratory", "salmeterol": "Respiratory",
    # Pain / Musculoskeletal
    "gabapentin": "Pain/Musculoskeletal", "pregabalin": "Pain/Musculoskeletal",
    "celecoxib": "Pain/Musculoskeletal", "tramadol": "Pain/Musculoskeletal",
    "cyclobenzaprine": "Pain/Musculoskeletal",
    # Infectious Disease
    "amoxicillin": "Infectious Disease", "azithromycin": "Infectious Disease",
    "doxycycline": "Infectious Disease", "levofloxacin": "Infectious Disease",
    "valacyclovir": "Infectious Disease",
    # Gastrointestinal
    "omeprazole": "Gastrointestinal", "pantoprazole": "Gastrointestinal",
    "ondansetron": "Gastrointestinal", "linaclotide": "Gastrointestinal",
}


def assign_category(generic_name: str) -> str:
    """Map generic drug name to therapeutic category."""
    if pd.isna(generic_name):
        return "Other"
    name_lower = str(generic_name).lower()
    for keyword, category in DRUG_CATEGORIES.items():
        if keyword in name_lower:
            return category
    return "Other"


def load_year(year: str) -> pd.DataFrame:
    """Load raw CSV for a given year."""
    path = RAW_DIR / f"partd_{year}.csv"
    if not path.exists():
        print(f"[WARN] {path} not found, skipping year {year}")
        return pd.DataFrame()
    
    print(f"[INFO] Loading {year}...")
    df = pd.read_csv(path, low_memory=False, usecols=list(KEEP_COLS.keys()))
    df = df.rename(columns=KEEP_COLS)
    df["year"] = int(year)
    return df


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and enrich the combined dataframe."""
    print("[INFO] Preprocessing...")

    # Drop rows missing critical fields
    df = df.dropna(subset=["state", "generic_name", "total_drug_cost"])

    # Coerce numerics
    for col in ["total_claims", "total_days_supply", "total_drug_cost", "total_beneficiaries"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Remove negative / zero cost rows
    df = df[df["total_drug_cost"] > 0]

    # Assign therapeutic category
    df["category"] = df["generic_name"].apply(assign_category)

    # Cost per claim
    df["cost_per_claim"] = np.where(
        df["total_claims"] > 0,
        df["total_drug_cost"] / df["total_claims"],
        0
    )

    # Cost per beneficiary
    df["cost_per_bene"] = np.where(
        df["total_beneficiaries"] > 0,
        df["total_drug_cost"] / df["total_beneficiaries"],
        0
    )

    # Clean state (remove territories, keep 50 states + DC)
    valid_states = {
        "AL","AK","AZ","AR","CA","CO","CT","DE","DC","FL","GA","HI","ID",
        "IL","IN","IA","KS","KY","LA","ME","MD","MA","MI","MN","MS","MO",
        "MT","NE","NV","NH","NJ","NM","NY","NC","ND","OH","OK","OR","PA",
        "RI","SC","SD","TN","TX","UT","VT","VA","WA","WV","WI","WY"
    }
    df = df[df["state"].isin(valid_states)]

    # Standardise string columns
    df["brand_name"] = df["brand_name"].fillna("Generic Only").str.strip().str.title()
    df["generic_name"] = df["generic_name"].str.strip().str.lower()
    df["specialty"] = df["specialty"].fillna("Unknown").str.strip().str.title()

    print(f"[INFO] Final shape: {df.shape}")
    return df


def aggregate_outputs(df: pd.DataFrame):
    """
    Pre-aggregate views used directly by Streamlit and Power BI.
    Saves smaller CSVs for fast loading.
    """
    print("[INFO] Creating aggregated views...")

    # 1. State-year summary
    state_year = df.groupby(["state", "year"]).agg(
        total_spend=("total_drug_cost", "sum"),
        total_claims=("total_claims", "sum"),
        total_benes=("total_beneficiaries", "sum"),
        unique_drugs=("generic_name", "nunique"),
        avg_cost_per_claim=("cost_per_claim", "mean"),
    ).reset_index()
    state_year.to_csv(PROCESSED_DIR / "state_year.csv", index=False)

    # 2. Drug-year summary
    drug_year = df.groupby(["generic_name", "brand_name", "category", "year"]).agg(
        total_spend=("total_drug_cost", "sum"),
        total_claims=("total_claims", "sum"),
        total_benes=("total_beneficiaries", "sum"),
        avg_cost_per_claim=("cost_per_claim", "mean"),
    ).reset_index()
    drug_year.to_csv(PROCESSED_DIR / "drug_year.csv", index=False)

    # 3. Category-year summary
    cat_year = df.groupby(["category", "year"]).agg(
        total_spend=("total_drug_cost", "sum"),
        total_claims=("total_claims", "sum"),
        drug_count=("generic_name", "nunique"),
    ).reset_index()
    cat_year.to_csv(PROCESSED_DIR / "category_year.csv", index=False)

    # 4. Specialty summary
    spec = df.groupby(["specialty", "year"]).agg(
        total_spend=("total_drug_cost", "sum"),
        total_claims=("total_claims", "sum"),
        prescriber_count=("npi", "nunique"),
    ).reset_index()
    spec.to_csv(PROCESSED_DIR / "specialty_year.csv", index=False)

    # 5. Full cleaned (row-level, used for drill-downs)
    df.to_csv(PROCESSED_DIR / "partd_clean.csv", index=False)

    print("[INFO] Saved to data/processed/:")
    for f in PROCESSED_DIR.iterdir():
        size_mb = f.stat().st_size / 1e6
        print(f"  {f.name}  ({size_mb:.1f} MB)")


if __name__ == "__main__":
    years = ["2019", "2020", "2021", "2022"]
    frames = [load_year(y) for y in years]
    frames = [f for f in frames if not f.empty]

    if not frames:
        print("[ERROR] No raw data files found in data/raw/")
        print("Download from: https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug")
    else:
        combined = pd.concat(frames, ignore_index=True)
        clean = preprocess(combined)
        aggregate_outputs(clean)
        print("\n[DONE] Preprocessing complete.")
