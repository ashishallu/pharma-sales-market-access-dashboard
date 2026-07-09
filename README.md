# Medicare Part D - Pharma Sales & Market Access Dashboard

**CMS Medicare Part D public data · Python · Streamlit · Power BI**

---

## What This Project Does

End-to-end analytics dashboard on U.S. Medicare Part D drug spending, covering $400B+ in annual drug spend across 50+ states, 200+ prescriber specialties, and 1M+ NPI-level records.

Built for two audiences:
- **Streamlit app** — engineering/DS audience, interactive filters, Plotly charts, live CSV upload support
- **Power BI report** — analyst/business audience, executive KPIs, DAX measures, map visuals

---

## Project Structure

```
Pharma Sales and Market Access Dashboard/
├── app.py                    ← Full Streamlit dashboard (dark mode, Plotly)
├── preprocess.py             ← Cleaning, enrichment, aggregation pipeline
├── download_data.py          ← CMS data download guide + API helper
├── export_powerbi.py         ← Exports multi-sheet Excel workbook for Power BI
├── trimmed_partd_data.csv    ← Pre-trimmed CMS sample (~1.38M rows, 5 columns)
├── PartD_PowerBI.xlsx        ← Pre-built Power BI workbook (demo data)
├── requirements.txt
├── config.toml               ← Streamlit dark theme config
└── README.md
```

---

## Quickstart

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Streamlit app (works immediately with demo data)
```bash
streamlit run app.py
```

> ⚡ The app launches in **Demo Mode** with synthetic baseline data — no data download needed to explore the UI.

### 3. Load the included sample dataset (optional)

A trimmed CMS Part D CSV (`trimmed_partd_data.csv`, ~1.38M rows) is included for direct upload:

1. Open the app → sidebar → **Upload Trimmed CMS CSV**
2. Select `trimmed_partd_data.csv`
3. Assign a year and click **🚀 Process Uploaded File**

The app auto-detects CMS column names, normalises them, and aggregates on the fly.

### 4. Use full CMS data (optional)

Download **Medicare Part D Prescribers by Provider and Drug** CSVs from:
> https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug

Download years: 2019, 2020, 2021, 2022  
Place in `data/raw/` as: `partd_2019.csv`, `partd_2020.csv`, etc.

```bash
python preprocess.py       # outputs to data/processed/
python export_powerbi.py   # outputs powerbi/PartD_PowerBI.xlsx
```

Open `PartD_PowerBI.xlsx` in Power BI Desktop and follow the printed DAX guide.

---

## Dashboard Features

### Streamlit App
| Section | Charts |
|---|---|
| KPI Row | Total drug spend · Total claims · Beneficiaries · Active specialties · Avg cost/claim |
| Specialty Spend Profiles | Top 10 specialties bar chart · Spend share donut |
| Geographic Distribution | USA choropleth map · Top 10 states bar chart |
| Prescriber Market Analysis | Bubble scatter: prescriber volume vs spend/prescriber, sized by claims |

**Sidebar controls:** year filter (checkbox per year), state filter (select all or individual), live CSV upload with year assignment.

### Power BI Report (4 pages)
| Page | Focus |
|---|---|
| Executive Overview | KPI cards, category trends, spend share |
| Geographic Analysis | Filled state map, regional breakdown |
| Drug Intelligence | Top drugs table, cost scatter, YoY comparison |
| Prescriber Patterns | Specialty spend, prescriber efficiency |

---

## Technical Stack

| Layer | Tools |
|---|---|
| Data | CMS Open Data — public, no auth required |
| Processing | Python, pandas, numpy |
| Streamlit app | Streamlit ≥1.32, Plotly ≥5.20, scikit-learn |
| Power BI | Excel import (openpyxl), DAX measures, built-in map visual |
| Theme | Dark mode (`config.toml`), custom CSS, Plotly dark layout |

---

## Data Processing Pipeline

`preprocess.py` handles:
- Column renaming from raw CMS schema (`Prscrbr_NPI`, `Tot_Drug_Cst`, etc.) to clean names
- Numeric coercion and zero-cost row removal
- Therapeutic category assignment via keyword mapping on generic drug names (8 categories: Cardiovascular, Diabetes, Oncology, Mental Health, Respiratory, Pain/Musculoskeletal, Infectious Disease, Gastrointestinal)
- State validation (50 states + DC; territories excluded)
- Derived metrics: `cost_per_claim`, `cost_per_bene`
- 5 aggregated output CSVs: `state_year`, `drug_year`, `category_year`, `specialty_year`, `partd_clean`

The Streamlit app also includes an **inline upload pipeline** that replicates the same column mapping and aggregation without needing `preprocess.py`.

---

## Included Sample Data

`trimmed_partd_data.csv` — a pre-processed subset of the CMS Part D dataset:
- **Rows:** ~1.38M prescriber-drug records
- **Columns:** `Prscrbr_State_Abrvtn`, `Prscrbr_Type`, `Tot_Clms`, `Tot_Drug_Cst`, `Tot_Benes`
- **Coverage:** 62 state/territory codes, 204 prescriber specialties
- **Source:** CMS Medicare Part D Prescribers by Provider and Drug (public domain)

> The app's column mapper auto-detects this schema on upload — no manual renaming needed.

---

## Key Analytical Insights (from CMS data)

- **Oncology** is the fastest-growing category (~10% YoY), driven by specialty biologics
- **Diabetes** spend accelerated 2021–2022 with GLP-1 agonist adoption (Ozempic, Jardiance, Dulaglutide)
- **California, Texas, Florida** consistently account for ~30% of national Part D spend
- **Oncologists and Endocrinologists** show the highest spend-per-prescriber ratios
- Average cost per claim rose ~18% from 2019 to 2022, outpacing general inflation

---

## Data Source

CMS Medicare Part D Prescribers by Provider and Drug  
Provider: Centers for Medicare & Medicaid Services  
License: Public Domain (U.S. Government Open Data)  
URL: https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers
