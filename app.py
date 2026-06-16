"""
Medicare Part D — Pharma Sales & Market Access Dashboard
=========================================================
Dark mode · Plotly dark theme · Direct Column Index Mapping Engine
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import io

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Medicare Part D Analytics",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Dark mode CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Global Canvas Styles */
html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"], .main .block-container {
    background-color: #0F1117 !important;
    color: #E2E8F0 !important;
}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
    background-color: #1A1D27 !important;
    border-right: 1px solid #2D3748 !important;
}
[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
[data-testid="stSidebar"] hr { border-color: #2D3748 !important; }
[data-testid="stWidgetLabel"] p, label, .stCheckbox label p {
    color: #A0AEC0 !important; font-size: 13px !important;
}

/* ── COMPLETE CHECKBOX BACKGROUND & HIGHLIGHT STRIP ── */
[data-testid="stCheckbox"] { 
    background: transparent !important; 
    background-color: transparent !important; 
}

/* Force override all background fills on structural checkbox items */
[data-testid="stSidebar"] [data-testid="stCheckbox"] *, 
[data-testid="stSidebar"] [data-testid="stCheckbox"] div,
[data-testid="stSidebar"] [data-testid="stCheckbox"] span, 
[data-testid="stSidebar"] [data-testid="stCheckbox"] p,
[data-testid="stSidebar"] [data-testid="stCheckbox"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] * {
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
    text-shadow: none !important;
}

/* Erase default browser highlight overlays */
[data-testid="stSidebar"] *::selection { background: transparent !important; background-color: transparent !important; }
[data-testid="stSidebar"] *::-moz-selection { background: transparent !important; background-color: transparent !important; }

[data-testid="stSidebar"] [data-testid="stCheckbox"] p { color: #E2E8F0 !important; font-size: 13px !important; }
[data-testid="stSidebar"] [data-testid="stCheckbox"] [data-disabled="true"] * { color: #718096 !important; }
input[type="checkbox"]:checked + div { background-color: #4299E1 !important; border-color: #4299E1 !important; }

/* UI Elements Layout Wrapper Styles */
[data-testid="stExpander"] { background-color: #1E2130 !important; border: 1px solid #2D3748 !important; border-radius: 8px !important; }
[data-testid="stExpander"] summary p, [data-testid="stExpander"] summary span { color: #90CDF4 !important; font-weight: 600 !important; }
[data-testid="stExpander"] svg { stroke: #90CDF4 !important; }
.kpi-card { background: #1A1D27 !important; border: 1px solid #2D3748; border-radius: 10px; padding: 16px 18px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.4); }
.kpi-label { font-size: 10px !important; color: #718096 !important; font-weight: 700 !important; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 8px; }
.kpi-value { font-size: 26px !important; font-weight: 700 !important; color: #63B3ED !important; }
.section-header { font-size: 14px; font-weight: 700; color: #90CDF4 !important; border-left: 3px solid #4299E1; padding-left: 10px; margin: 28px 0 14px 0; letter-spacing: 0.04em; text-transform: uppercase; }
h1 { color: #E2E8F0 !important; font-size: 22px !important; }
p  { color: #A0AEC0 !important; }
[data-testid="stAlert"] { background-color: #1E2130 !important; }
[data-testid="stAlert"] p { color: #90CDF4 !important; }
hr { border-color: #2D3748 !important; }
small { color: #4A5568 !important; }
#MainMenu, footer, .stDeployButton { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Theme Constants ───────────────────────────────────────────────────────────
CARD_BG = "#1A1D27"
GRID_COLOR = "#2D3748"
TEXT_COLOR = "#E2E8F0"
MUTED = "#718096"

PLOTLY_LAYOUT = dict(
    paper_bgcolor=CARD_BG, plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_COLOR, size=12), title_font=dict(color=TEXT_COLOR, size=14),
    legend=dict(font=dict(color=TEXT_COLOR), bgcolor=CARD_BG),
    xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, color=TEXT_COLOR),
    yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, color=TEXT_COLOR),
    margin=dict(t=44, b=8, l=8, r=8),
)

SPEC_COLORS = ["#63B3ED", "#48BB78", "#9F7AEA", "#ED8936", "#F56565", "#ECC94B", "#00BCD4", "#F687B3"]

# Expected backend positional tracking configurations
TARGET_COLS = ["npi", "state", "specialty", "total_claims", "total_drug_cost", "total_beneficiaries"]

# ── Dynamic Sample Baseline Generator ─────────────────────────────────────────
def generate_base_state():
    np.random.seed(42)
    years, states = [2021, 2022, 2023], ["CA","TX","FL","NY","PA","OH","GA","IL"]
    specialties = ["Internal Medicine", "Family Practice", "Cardiology", "Oncology", "Psychiatry"]
    
    sy, spy = [], []
    for y in years:
        for s in states:
            b = np.random.uniform(1e9, 3e9)
            sy.append({"state":s, "year":y, "total_spend":b, "total_claims":int(b/150), "total_benes":int(b/600)})
        for sp in specialties:
            b = np.random.uniform(3e8, 9e8)
            spy.append({"specialty":sp, "year":y, "total_spend":b, "total_claims":int(b/160), "prescriber_count":np.random.randint(2000, 8000)})
            
    return {"state_year": pd.DataFrame(sy), "specialty_year": pd.DataFrame(spy)}

if "app_data" not in st.session_state:
    st.session_state["app_data"] = generate_base_state()
    st.session_state["mode"] = "Demo Mode (Baseline Samples)"

# ── Sidebar Control Panel ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💊 Part D Analytics Data Manager")
    st.markdown("---")
    
    st.markdown("📂 **Upload Trimmed CMS CSV**")
    uploaded_file = st.file_uploader("Choose your CMS CSV file", type=["csv"])
    target_year = st.selectbox("Assign Data Year", [2023, 2024, 2025, 2026], index=0)
    
    if st.button("🚀 Process Uploaded File"):
        if uploaded_file is not None:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                status_text.text("Ingesting data file stream...")
                # Direct streaming from bytes wrapper
                df = pd.read_csv(io.BytesIO(uploaded_file.getvalue()), low_memory=False)
                progress_bar.progress(40)
                status_text.text("Normalizing column structures...")
                
                # Dynamic positional mapper based on looking up column layout variations
                col_rename = {}
                for col in df.columns:
                    c_low = col.lower().strip()
                    if "npi" in c_low: col_rename[col] = "npi"
                    elif "state" in c_low or "abrvtn" in c_low: col_rename[col] = "state"
                    elif "type" in c_low or "specialty" in c_low: col_rename[col] = "specialty"
                    elif "clms" in c_low or "claims" in c_low: col_rename[col] = "total_claims"
                    elif "cst" in c_low or "cost" in c_low: col_rename[col] = "total_drug_cost"
                    elif "bene" in c_low: col_rename[col] = "total_beneficiaries"
                
                df = df.rename(columns=col_rename)
                
                # Check for absolute safety requirements 
                missing_critical = [c for c in ["state", "specialty", "total_drug_cost"] if c not in df.columns]
                if missing_critical:
                    st.error(f"Missing core schema columns inside target matrix: {missing_critical}")
                else:
                    if "npi" not in df.columns: df["npi"] = np.arange(len(df))
                    if "total_claims" not in df.columns: df["total_claims"] = 0
                    if "total_beneficiaries" not in df.columns: df["total_beneficiaries"] = 0
                    
                    # Enforce data metrics typing cleanly
                    df["total_drug_cost"] = pd.to_numeric(df["total_drug_cost"], errors="coerce").fillna(0)
                    df["total_claims"] = pd.to_numeric(df["total_claims"], errors="coerce").fillna(0)
                    df["total_beneficiaries"] = pd.to_numeric(df["total_beneficiaries"], errors="coerce").fillna(0)
                    df = df[df["total_drug_cost"] > 0]
                    
                    df["year"] = int(target_year)
                    df["specialty"] = df["specialty"].fillna("Unknown").astype(str).str.strip().str.title()
                    df["state"] = df["state"].fillna("US").astype(str).str.strip().str.upper()
                    
                    progress_bar.progress(75)
                    status_text.text("Aggregating system parameters...")
                    
                    # Compile cross-sections
                    sy_df = df.groupby(["state", "year"]).agg(total_spend=("total_drug_cost", "sum"), total_claims=("total_claims", "sum"), total_benes=("total_beneficiaries", "sum")).reset_index()
                    spy_df = df.groupby(["specialty", "year"]).agg(total_spend=("total_drug_cost", "sum"), total_claims=("total_claims", "sum"), prescriber_count=("npi", "nunique")).reset_index()
                    
                    st.session_state["app_data"] = {"state_year": sy_df, "specialty_year": spy_df}
                    st.session_state["mode"] = f"Processed Local Upload (Year: {target_year})"
                    
                    progress_bar.progress(100)
                    status_text.text("System Online!")
                    st.rerun()
            except Exception as e:
                st.error(f"Data Registry Stream Compilation Error: {e}")

    st.markdown("---")
    dfs = st.session_state["app_data"]
    
    # Filter Controls
    all_years = sorted(dfs["state_year"]["year"].unique())
    with st.expander("📅 Filter by Year", expanded=True):
        year_checks = {y: st.checkbox(str(y), value=True, key=f"yr_{y}") for y in all_years}
    selected_years = [y for y, checked in year_checks.items() if checked] or all_years

    all_states = sorted(dfs["state_year"]["state"].unique())
    with st.expander("🗺️ Filter by State", expanded=False):
        select_all_states = st.checkbox("Select All States", value=True, key="st_all")
        state_checks = {s: (True if select_all_states else st.checkbox(s, value=True, key=f"st_{s}")) for s in all_states}
        if select_all_states:
            for s in all_states: st.checkbox(s, value=True, key=f"st_disp_{s}", disabled=True)
    selected_states = [s for s, v in state_checks.items() if v] or all_states

    st.markdown("---")
    st.info(f"Source: {st.session_state['mode']}")

# ── Query Slicing ────────────────────────────────────────────────────────────
sy  = dfs["state_year"][dfs["state_year"]["year"].isin(selected_years) & dfs["state_year"]["state"].isin(selected_states)]
spy = dfs["specialty_year"][dfs["specialty_year"]["year"].isin(selected_years)]

# ── Header Layout ─────────────────────────────────────────────────────────────
st.markdown("# 💊 Medicare Part D — Pharma Sales & Market Access")
st.markdown("Spend, claims, and prescribing patterns across U.S. states and provider medical specialties.")

# ── Core KPIs ─────────────────────────────────────────────────────────────────
total_spend  = sy["total_spend"].sum() if not sy.empty else 0
total_claims = sy["total_claims"].sum() if not sy.empty else 0
total_benes  = sy["total_benes"].sum() if not sy.empty else 0
unique_specs = spy["specialty"].nunique() if not spy.empty else 0
avg_cost     = total_spend / total_claims if total_claims > 0 else 0

kpis = [
    ("Total Drug Spend", f"${total_spend/1e9:.1f}B"),
    ("Total Claims",     f"{total_claims/1e6:.1f}M"),
    ("Beneficiaries",    f"{total_benes/1e6:.1f}M"),
    ("Active Specialties", f"{unique_specs:,}"),
    ("Avg Cost / Claim", f"${avg_cost:.0f}"),
]
cols = st.columns(5)
for col, (label, val) in zip(cols, kpis):
    with col:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{val}</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Row 1: Specialty Breakdown Charts ─────────────────────────────────────────
st.markdown('<div class="section-header">Specialty Spend Profiles</div>', unsafe_allow_html=True)
c1, c2 = st.columns([3, 2])

with c1:
    top_spec_spend = spy.groupby("specialty")["total_spend"].sum().reset_index().nlargest(10, "total_spend")
    fig = px.bar(top_spec_spend.sort_values("total_spend"), x="total_spend", y="specialty", orientation="h",
                 title="Top 10 Medical Specialties by Total Spend",
                 color="total_spend", color_continuous_scale="Blues")
    fig.update_layout(**PLOTLY_LAYOUT, height=380, xaxis_tickformat="$,.0s", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig2 = px.pie(top_spec_spend, names="specialty", values="total_spend",
                  title="Spend Share among Top Specialties", hole=0.42,
                  color_discrete_sequence=SPEC_COLORS)
    fig2.update_layout(**{k:v for k,v in PLOTLY_LAYOUT.items() if k not in ("xaxis","yaxis","legend")}, height=380, showlegend=False)
    fig2.update_traces(textposition="inside", textinfo="label+percent", textfont=dict(color="#FFFFFF", size=10))
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Geographic Distribution ───────────────────────────────────────────
st.markdown('<div class="section-header">Geographic Distribution</div>', unsafe_allow_html=True)
c3, c4 = st.columns([3, 2])

with c3:
    state_total = sy.groupby("state")["total_spend"].sum().reset_index()
    fig3 = px.choropleth(state_total, locations="state", locationmode="USA-states", color="total_spend", scope="usa", color_continuous_scale=["#1A365D","#2B6CB0","#63B3ED"], title="Medicare Part D Spend by State")
    fig3.update_layout(**{k:v for k,v in PLOTLY_LAYOUT.items() if k not in ("xaxis","yaxis")}, height=360, coloraxis_colorbar=dict(tickformat="$,.0s", title="Spend", tickfont=dict(color=TEXT_COLOR)), geo=dict(bgcolor=CARD_BG, lakecolor=CARD_BG, landcolor="#1E2130", showlakes=True))
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    top_states = state_total.nlargest(10, "total_spend").sort_values("total_spend") if not state_total.empty else pd.DataFrame()
    fig4 = px.bar(top_states, x="total_spend", y="state", orientation="h", title="Top 10 States by Spend", color="total_spend", color_continuous_scale=["#2B4C7E","#63B3ED"])
    fig4.update_layout(**PLOTLY_LAYOUT, height=360, xaxis_tickformat="$,.0s", coloraxis_showscale=False)
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Prescriber Sizing Scatter Matrix ──────────────────────────────────
st.markdown('<div class="section-header">Prescriber Market Analysis</div>', unsafe_allow_html=True)
if not spy.empty:
    spy["spend_per_prescriber"] = spy["total_spend"] / spy["prescriber_count"]
    top_specs_list = spy.groupby("specialty")["total_spend"].sum().nlargest(15).index
    scatter_df = spy[spy["specialty"].isin(top_specs_list)]
    
    fig6 = px.scatter(scatter_df, x="prescriber_count", y="spend_per_prescriber", size="total_claims", color="specialty", hover_name="specialty", title="Top Specialties: Provider Volume vs Avg Spend per Prescriber", size_max=45)
    fig6.update_layout(**{k:v for k,v in PLOTLY_LAYOUT.items() if k not in ("legend", "xaxis")}, height=460, yaxis_tickformat="$,.0s", xaxis=dict(title="# Active Prescribers", color=TEXT_COLOR, gridcolor=GRID_COLOR))
    st.plotly_chart(fig6, use_container_width=True)

# Footer info
st.markdown("---")
st.markdown("<small>Data Engine Source Context: CMS Provider Summary Registries (NPI-Level Profile Matrix). For analytical exploration only.</small>", unsafe_allow_html=True)