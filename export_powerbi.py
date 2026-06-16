"""
Power BI Export Script
======================
Exports preprocessed CMS Part D data as Excel workbook with multiple sheets,
optimised for Power BI import.

Run after preprocess.py:
    python scripts/export_powerbi.py

Output: powerbi/PartD_PowerBI.xlsx
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
POWERBI_DIR = Path(__file__).parent.parent / "powerbi"
POWERBI_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = POWERBI_DIR / "PartD_PowerBI.xlsx"


def load_or_generate() -> dict:
    """Load processed CSVs, or generate synthetic demo data if missing."""
    files = {
        "StateYear": PROCESSED_DIR / "state_year.csv",
        "DrugYear": PROCESSED_DIR / "drug_year.csv",
        "CategoryYear": PROCESSED_DIR / "category_year.csv",
        "SpecialtyYear": PROCESSED_DIR / "specialty_year.csv",
    }

    dfs = {}
    missing = []
    for sheet, path in files.items():
        if path.exists():
            dfs[sheet] = pd.read_csv(path)
        else:
            missing.append(sheet)

    if missing:
        print(f"[WARN] Missing: {missing}. Generating synthetic demo data...")
        dfs = generate_demo_data()

    return dfs


def generate_demo_data() -> dict:
    """Synthetic data matching real CMS structure for demo/dev purposes."""
    np.random.seed(42)
    years = [2019, 2020, 2021, 2022]

    states = ["CA", "TX", "FL", "NY", "PA", "IL", "OH", "GA", "NC", "MI",
              "NJ", "VA", "WA", "AZ", "MA", "TN", "IN", "MO", "MD", "WI",
              "MN", "CO", "AL", "SC", "LA", "KY", "OR", "OK", "CT", "IA"]

    categories = ["Cardiovascular", "Diabetes", "Oncology", "Mental Health",
                  "Respiratory", "Pain/Musculoskeletal", "Infectious Disease", "Gastrointestinal"]

    top_drugs = [
        ("atorvastatin", "Lipitor", "Cardiovascular"),
        ("semaglutide", "Ozempic", "Diabetes"),
        ("ibrutinib", "Imbruvica", "Oncology"),
        ("apixaban", "Eliquis", "Cardiovascular"),
        ("insulin glargine", "Lantus", "Diabetes"),
        ("empagliflozin", "Jardiance", "Diabetes"),
        ("lenalidomide", "Revlimid", "Oncology"),
        ("quetiapine", "Seroquel", "Mental Health"),
        ("fluticasone", "Advair", "Respiratory"),
        ("gabapentin", "Neurontin", "Pain/Musculoskeletal"),
        ("rosuvastatin", "Crestor", "Cardiovascular"),
        ("duloxetine", "Cymbalta", "Mental Health"),
        ("tiotropium", "Spiriva", "Respiratory"),
        ("metformin", "Glucophage", "Diabetes"),
        ("lisinopril", "Zestril", "Cardiovascular"),
        ("omeprazole", "Prilosec", "Gastrointestinal"),
        ("amoxicillin", "Amoxil", "Infectious Disease"),
        ("celecoxib", "Celebrex", "Pain/Musculoskeletal"),
        ("budesonide", "Pulmicort", "Respiratory"),
        ("aripiprazole", "Abilify", "Mental Health"),
    ]

    specialties = ["Internal Medicine", "Family Practice", "Cardiology",
                   "Endocrinology", "Oncology", "Psychiatry", "Pulmonology", "Neurology",
                   "General Practice", "Gastroenterology"]

    base_cat_spend = {
        "Cardiovascular": 12e9, "Diabetes": 18e9, "Oncology": 22e9,
        "Mental Health": 7e9, "Respiratory": 9e9, "Pain/Musculoskeletal": 5e9,
        "Infectious Disease": 4e9, "Gastrointestinal": 6e9
    }
    cat_growth = {
        "Oncology": 0.10, "Diabetes": 0.08, "Cardiovascular": 0.04,
        "Mental Health": 0.05, "Respiratory": 0.03, "Pain/Musculoskeletal": 0.02,
        "Infectious Disease": 0.06, "Gastrointestinal": 0.04
    }

    # ── StateYear ──
    sy_rows = []
    for y in years:
        for s in states:
            pop_factor = np.random.uniform(0.5, 3.5)
            sy_rows.append({
                "State": s,
                "Year": y,
                "Total_Spend_USD": round(pop_factor * 1.8e9 * (1.04 ** (y - 2019)), 0),
                "Total_Claims": int(pop_factor * 9e6 * (1.03 ** (y - 2019))),
                "Total_Beneficiaries": int(pop_factor * 3.2e6),
                "Unique_Drugs": np.random.randint(180, 420),
                "Avg_Cost_Per_Claim_USD": round(np.random.uniform(140, 290), 2),
            })
    state_year = pd.DataFrame(sy_rows)

    # ── CategoryYear ──
    cy_rows = []
    for y in years:
        for cat in categories:
            b = base_cat_spend[cat]
            g = cat_growth[cat]
            cy_rows.append({
                "Category": cat,
                "Year": y,
                "Total_Spend_USD": round(b * (1 + g) ** (y - 2019), 0),
                "Total_Claims": int(b / 200 * (1 + g * 0.5) ** (y - 2019)),
                "Drug_Count": np.random.randint(12, 60),
            })
    category_year = pd.DataFrame(cy_rows)

    # ── DrugYear ──
    dy_rows = []
    for y in years:
        for generic, brand, cat in top_drugs:
            b = np.random.uniform(5e8, 4e9)
            g = cat_growth.get(cat, 0.04)
            dy_rows.append({
                "Generic_Name": generic.title(),
                "Brand_Name": brand,
                "Category": cat,
                "Year": y,
                "Total_Spend_USD": round(b * (1 + g) ** (y - 2019), 0),
                "Total_Claims": int(b / 210),
                "Total_Beneficiaries": int(b / 520),
                "Avg_Cost_Per_Claim_USD": round(np.random.uniform(90, 900), 2),
            })
    drug_year = pd.DataFrame(dy_rows)

    # ── SpecialtyYear ──
    sp_rows = []
    for y in years:
        for sp in specialties:
            b = np.random.uniform(1.5e8, 9e8)
            sp_rows.append({
                "Specialty": sp,
                "Year": y,
                "Total_Spend_USD": round(b * (1.04 ** (y - 2019)), 0),
                "Total_Claims": int(b / 185),
                "Prescriber_Count": np.random.randint(800, 28000),
                "Spend_Per_Prescriber_USD": round(b / np.random.randint(800, 28000), 2),
            })
    specialty_year = pd.DataFrame(sp_rows)

    # ── Date Table (for Power BI time intelligence) ──
    date_rows = []
    for y in years:
        for m in range(1, 13):
            import calendar
            date_rows.append({
                "Year": y,
                "Month": m,
                "Month_Name": calendar.month_name[m],
                "Quarter": f"Q{(m-1)//3+1}",
                "Year_Month": f"{y}-{m:02d}",
            })
    date_table = pd.DataFrame(date_rows)

    # ── State Metadata (for map visuals) ──
    state_meta = {
        "CA": ("California", 39538223, "West"),
        "TX": ("Texas", 29145505, "South"),
        "FL": ("Florida", 21538187, "South"),
        "NY": ("New York", 20201249, "Northeast"),
        "PA": ("Pennsylvania", 13002700, "Northeast"),
        "IL": ("Illinois", 12812508, "Midwest"),
        "OH": ("Ohio", 11799448, "Midwest"),
        "GA": ("Georgia", 10711908, "South"),
        "NC": ("North Carolina", 10439388, "South"),
        "MI": ("Michigan", 10077331, "Midwest"),
        "NJ": ("New Jersey", 9288994, "Northeast"),
        "VA": ("Virginia", 8631393, "South"),
        "WA": ("Washington", 7705281, "West"),
        "AZ": ("Arizona", 7151502, "West"),
        "MA": ("Massachusetts", 7029917, "Northeast"),
        "TN": ("Tennessee", 6910840, "South"),
        "IN": ("Indiana", 6785528, "Midwest"),
        "MO": ("Missouri", 6154913, "Midwest"),
        "MD": ("Maryland", 6177224, "South"),
        "WI": ("Wisconsin", 5893718, "Midwest"),
        "MN": ("Minnesota", 5706494, "Midwest"),
        "CO": ("Colorado", 5773714, "West"),
        "AL": ("Alabama", 5024279, "South"),
        "SC": ("South Carolina", 5118425, "South"),
        "LA": ("Louisiana", 4657757, "South"),
        "KY": ("Kentucky", 4505836, "South"),
        "OR": ("Oregon", 4237256, "West"),
        "OK": ("Oklahoma", 3959353, "South"),
        "CT": ("Connecticut", 3605944, "Northeast"),
        "IA": ("Iowa", 3190369, "Midwest"),
    }
    sm_rows = [{"State_Code": k, "State_Name": v[0], "Population_2020": v[1], "Region": v[2]}
               for k, v in state_meta.items() if k in states]
    state_dim = pd.DataFrame(sm_rows)

    return {
        "StateYear": state_year,
        "CategoryYear": category_year,
        "DrugYear": drug_year,
        "SpecialtyYear": specialty_year,
        "DateTable": date_table,
        "StateDimension": state_dim,
    }


def add_calculated_columns(dfs: dict) -> dict:
    """Add Power BI-friendly pre-calculated columns."""
    if "StateYear" in dfs:
        df = dfs["StateYear"]
        col = "Total_Spend_USD" if "Total_Spend_USD" in df.columns else "total_spend"
        clm = "Total_Claims" if "Total_Claims" in df.columns else "total_claims"
        df["Spend_Billion"] = (df[col] / 1e9).round(2)
        df["Claims_Million"] = (df[clm] / 1e6).round(2)
        dfs["StateYear"] = df

    if "CategoryYear" in dfs:
        df = dfs["CategoryYear"]
        col = "Total_Spend_USD" if "Total_Spend_USD" in df.columns else "total_spend"
        df["Spend_Billion"] = (df[col] / 1e9).round(2)
        dfs["CategoryYear"] = df

    return dfs


def write_excel(dfs: dict, output_path: Path):
    """Write all tables to a single Excel workbook."""
    print(f"[INFO] Writing Excel workbook: {output_path}")
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, df in dfs.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"  Sheet '{sheet_name}': {len(df)} rows × {len(df.columns)} cols")
    print(f"\n[DONE] Saved: {output_path}")


def print_powerbi_guide():
    """Print step-by-step Power BI import guide."""
    guide = """
╔══════════════════════════════════════════════════════════════════╗
║           POWER BI SETUP GUIDE — Medicare Part D                ║
╚══════════════════════════════════════════════════════════════════╝

1. IMPORT DATA
   File → Get Data → Excel Workbook → select PartD_PowerBI.xlsx
   Load all sheets: StateYear, CategoryYear, DrugYear, SpecialtyYear,
                    DateTable, StateDimension

2. DATA MODEL (Relationships)
   StateYear[State]        → StateDimension[State_Code]  (Many-to-One)
   StateYear[Year]         → DateTable[Year]              (Many-to-One)
   CategoryYear[Year]      → DateTable[Year]              (Many-to-One)
   DrugYear[Year]          → DateTable[Year]              (Many-to-One)
   DrugYear[Category]      → CategoryYear[Category]       (Many-to-One)
   SpecialtyYear[Year]     → DateTable[Year]              (Many-to-One)

3. DAX MEASURES (create in a Measures table)

   Total Spend ($B) =
     DIVIDE(SUM(StateYear[Total_Spend_USD]), 1e9)

   Total Claims (M) =
     DIVIDE(SUM(StateYear[Total_Claims]), 1e6)

   Avg Cost per Claim =
     DIVIDE(SUM(StateYear[Total_Spend_USD]), SUM(StateYear[Total_Claims]))

   YoY Spend Growth % =
     VAR CurrYear = SUM(StateYear[Total_Spend_USD])
     VAR PrevYear = CALCULATE(SUM(StateYear[Total_Spend_USD]),
                               DATEADD(DateTable[Year], -1, YEAR))
     RETURN DIVIDE(CurrYear - PrevYear, PrevYear)

   Top Drug Category =
     TOPN(1, VALUES(CategoryYear[Category]),
          CALCULATE(SUM(CategoryYear[Total_Spend_USD])))

4. RECOMMENDED VISUALS

   Page 1 — Executive Overview
   ├── KPI Cards: Total Spend, Claims, Beneficiaries, Avg Cost/Claim
   ├── Stacked Area Chart: CategoryYear[Year] vs Total_Spend_USD by Category
   ├── Donut Chart: CategoryYear[Category] share of total spend
   └── Slicer: Year (DateTable), Category

   Page 2 — Geographic Analysis
   ├── Filled Map: StateYear[State] colored by Total_Spend_USD
   ├── Bar Chart: Top 10 states by spend
   ├── Line Chart: State spend trend over years
   └── Slicer: Region (StateDimension), Year

   Page 3 — Drug Intelligence
   ├── Bar Chart: DrugYear top 15 drugs by spend
   ├── Scatter Plot: Avg_Cost_Per_Claim vs Total_Claims, size=Total_Beneficiaries
   ├── Table: Drug name, brand, category, spend, claims, YoY growth
   └── Slicer: Category, Year

   Page 4 — Prescriber Patterns
   ├── Bar Chart: Specialty by total spend
   ├── Scatter: Prescriber_Count vs Spend_Per_Prescriber
   ├── Line: Specialty spend trend over years
   └── Slicer: Specialty, Year

5. THEME
   Colors: #1A3C6E (dark navy), #2B6CB0 (blue), #4299E1 (light blue)
   Apply via: View → Themes → Customize current theme
    """
    print(guide)


if __name__ == "__main__":
    dfs = load_or_generate()
    dfs = add_calculated_columns(dfs)
    write_excel(dfs, OUTPUT_PATH)
    print_powerbi_guide()
