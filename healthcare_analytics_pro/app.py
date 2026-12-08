from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent


@st.cache_data
def load_default_dataset() -> pd.DataFrame:
    csv_path = BASE_DIR / "data" / "enterprise_healthcare_data.csv"
    return pd.read_csv(csv_path)


st.set_page_config(
    page_title="MedPulse | Enterprise Healthcare Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Executive Light-Theme SaaS Styling (inspired by modern clinical BI dashboards)
st.markdown("""
<style>
    .stApp {
        background-color: #F4F6F9;
    }
    .kpi-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
        border: 1px solid #E2E8F0;
        margin-bottom: 10px;
    }
    .kpi-title {
        font-size: 0.82rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.2;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #10B981;
        font-weight: 600;
        margin-top: 4px;
    }
    .kpi-sub-warn {
        font-size: 0.78rem;
        color: #F59E0B;
        font-weight: 600;
        margin-top: 4px;
    }
    .highlight-banner {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
        color: white;
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25);
    }
    .section-header {
        font-size: 1.05rem;
        font-weight: 700;
        color: #1E293B;
        margin-top: 8px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Top Header Bar
head_left, head_right = st.columns([3, 1])
with head_left:
    st.markdown("## 🏥 MedPulse Clinical & Outbreak Intelligence")
    st.caption("Executive Hospital Operations, Regional Disease Surveillance, Bed Occupancy & Financial Analytics")
with head_right:
    data_mode = st.selectbox(
        "Dataset Source",
        ["Built-in Enterprise Dataset (3,000 Rows)", "Upload Custom CSV File"],
        label_visibility="collapsed"
    )

df = None
if data_mode == "Upload Custom CSV File":
    uploaded = st.file_uploader("Upload Your Healthcare CSV File", type=["csv"])
    if uploaded:
        df = pd.read_csv(uploaded)
else:
    csv_path = BASE_DIR / "data" / "enterprise_healthcare_data.csv"
    if csv_path.exists():
        df = load_default_dataset()

if df is None or df.empty:
    st.info("Upload a CSV file above to automatically generate your clinical & operational dashboard.")
    st.stop()

# Sidebar: Dynamic Column Mapping & Slicers
with st.sidebar:
    st.markdown("### ⚙️ Schema Mapping")
    cols = list(df.columns)

    def find_col(keywords, default=0):
        for kw in keywords:
            for idx, c in enumerate(cols):
                if kw in c.lower():
                    return idx
        return min(default, len(cols) - 1)

    date_col = st.selectbox("Admission Date", cols, index=find_col(["date", "admission", "time"]))
    region_col = st.selectbox("Region / Zone", cols, index=find_col(["region", "zone", "state", "city"]))
    disease_col = st.selectbox("Disease / Condition", cols, index=find_col(["disease", "diagnosis", "condition"]))

    opt_cols = ["None"] + cols
    dept_col = st.selectbox("Department", opt_cols, index=find_col(["dept", "department"], -1) + 1 if any("dept" in c.lower() or "department" in c.lower() for c in cols) else 0)
    age_col = st.selectbox("Patient Age", opt_cols, index=find_col(["age"], -1) + 1 if any("age" in c.lower() for c in cols) else 0)
    stay_col = st.selectbox("Length of Stay (Days)", opt_cols, index=find_col(["stay", "days"], -1) + 1 if any("stay" in c.lower() or "days" in c.lower() for c in cols) else 0)
    cost_col = st.selectbox("Billing / Revenue", opt_cols, index=find_col(["cost", "billing", "amount", "revenue"], -1) + 1 if any(k in c.lower() for c in cols for k in ["cost", "billing", "amount"]) else 0)
    outcome_col = st.selectbox("Clinical Outcome", opt_cols, index=find_col(["outcome", "status"], -1) + 1 if any("outcome" in c.lower() or "status" in c.lower() for c in cols) else 0)

# Preprocess Dates & Seasons
work_df = df.copy()
work_df[date_col] = pd.to_datetime(work_df[date_col], errors="coerce")
work_df = work_df.dropna(subset=[date_col, region_col, disease_col])

work_df["Year"] = work_df[date_col].dt.year
work_df["Month_Num"] = work_df[date_col].dt.month
work_df["Month_Name"] = work_df[date_col].dt.strftime("%b")
work_df["Year_Month"] = work_df[date_col].dt.to_period("M").astype(str)


def map_season(m):
    if m in [12, 1, 2]:
        return "Winter"
    elif m in [3, 4, 5]:
        return "Summer"
    elif m in [6, 7, 8, 9]:
        return "Monsoon"
    return "Post-Monsoon"


work_df["Season"] = work_df["Month_Num"].apply(map_season)

# Sidebar Interactive Slicers
with st.sidebar:
    st.divider()
    st.markdown("### 🔍 Interactive Slicers")
    years = sorted(work_df["Year"].unique())
    sel_years = st.multiselect("Year", years, default=years)

    regions_list = sorted(work_df[region_col].astype(str).unique())
    sel_regions = st.multiselect("Region / Zone", regions_list, default=regions_list)

    diseases_list = sorted(work_df[disease_col].astype(str).unique())
    sel_diseases = st.multiselect("Disease", diseases_list, default=diseases_list)

    seasons_list = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
    sel_seasons = st.multiselect("Season", seasons_list, default=seasons_list)

fdf = work_df[
    (work_df["Year"].isin(sel_years)) &
    (work_df[region_col].astype(str).isin(sel_regions)) &
    (work_df[disease_col].astype(str).isin(sel_diseases)) &
    (work_df["Season"].isin(sel_seasons))
]

if fdf.empty:
    st.warning("No records match your active filters. Please widen your sidebar selections.")
    st.stop()

# Compute Executive KPIs
total_patients = len(fdf)
top_disease = fdf[disease_col].mode()[0]
top_disease_count = int((fdf[disease_col] == top_disease).sum())
top_region = fdf[region_col].mode()[0]
peak_season = fdf["Season"].mode()[0]

if stay_col != "None":
    fdf[stay_col] = pd.to_numeric(fdf[stay_col], errors="coerce")
    avg_stay = fdf[stay_col].mean()
else:
    avg_stay = 0.0

if cost_col != "None":
    fdf[cost_col] = pd.to_numeric(fdf[cost_col], errors="coerce")
    total_rev = fdf[cost_col].sum()
else:
    total_rev = 0.0

if outcome_col != "None":
    readm_rate = (fdf[outcome_col].astype(str).str.contains("Readmit|Critical", case=False).mean()) * 100
else:
    readm_rate = 0.0

# 6-Card Executive KPI Strip (matching reference dashboards)
k1, k2, k3, k4, k5, k6 = st.columns(6)
with k1:
    st.markdown(f"""<div class="kpi-card"><div class="kpi-title">Total Admissions</div><div class="kpi-value">{total_patients:,}</div><div class="kpi-sub">Active Filtered Cohort</div></div>""", unsafe_allow_html=True)
with k2:
    st.markdown(f"""<div class="kpi-card"><div class="kpi-title">Primary Outbreak</div><div class="kpi-value" style="font-size:1.35rem;">{top_disease}</div><div class="kpi-sub-warn">{top_disease_count:,} Cases ({top_disease_count/total_patients*100:.1f}%)</div></div>""", unsafe_allow_html=True)
with k3:
    st.markdown(f"""<div class="kpi-card"><div class="kpi-title">Hotspot Region</div><div class="kpi-value" style="font-size:1.45rem;">{top_region}</div><div class="kpi-sub">Highest Regional Load</div></div>""", unsafe_allow_html=True)
with k4:
    st.markdown(f"""<div class="kpi-card"><div class="kpi-title">Peak Season</div><div class="kpi-value" style="font-size:1.45rem;">{peak_season}</div><div class="kpi-sub-warn">Seasonal Surge Window</div></div>""", unsafe_allow_html=True)
with k5:
    stay_disp = f"{avg_stay:.1f} Days" if stay_col != "None" else "N/A"
    st.markdown(f"""<div class="kpi-card"><div class="kpi-title">Avg Length of Stay</div><div class="kpi-value" style="font-size:1.45rem;">{stay_disp}</div><div class="kpi-sub">Bed Turnover Metric</div></div>""", unsafe_allow_html=True)
with k6:
    rev_disp = f"₹{total_rev/1e5:.2f}L" if cost_col != "None" else f"{readm_rate:.1f}%"
    rev_label = "Total Billing" if cost_col != "None" else "Critical / Readm."
    st.markdown(f"""<div class="kpi-card"><div class="kpi-title">{rev_label}</div><div class="kpi-value" style="font-size:1.45rem;">{rev_disp}</div><div class="kpi-sub">Financial & Risk KPI</div></div>""", unsafe_allow_html=True)

# Multi-Page Navigation Tabs
tab_exec, tab_season, tab_region, tab_ops, tab_records = st.tabs([
    "📊 Executive Overview",
    "🌡️ Peak Season & Outbreak Matrix",
    "🗺️ Regional & Geo Surveillance",
    "🏥 Department, Bed & Financial Ops",
    "📋 Patient Directory & Export"
])

# TAB 1: EXECUTIVE OVERVIEW
with tab_exec:
    row1_c1, row1_c2, row1_c3 = st.columns([2.2, 1.3, 1.3])

    with row1_c1:
        monthly_all = fdf.groupby("Year_Month").size().reset_index(name="Admissions").sort_values("Year_Month")
        fig_area = px.area(
            monthly_all, x="Year_Month", y="Admissions",
            title="Patient Admission Trajectory (Monthly Trend)",
            color_discrete_sequence=["#2563EB"]
        )
        fig_area.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=20, r=20, t=45, b=20), height=320)
        st.plotly_chart(fig_area, use_container_width=True)

    with row1_c2:
        if dept_col != "None":
            dept_counts = fdf[dept_col].value_counts().reset_index()
            dept_counts.columns = ["Department", "Cases"]
            fig_pie = px.pie(
                dept_counts, names="Department", values="Cases", hole=0.45,
                title="Admissions by Department",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
        else:
            dis_counts = fdf[disease_col].value_counts().reset_index()
            dis_counts.columns = ["Disease", "Cases"]
            fig_pie = px.pie(
                dis_counts, names="Disease", values="Cases", hole=0.45,
                title="Admissions by Disease",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
        fig_pie.update_layout(paper_bgcolor="white", margin=dict(l=10, r=10, t=45, b=10), height=320, showlegend=True)
        st.plotly_chart(fig_pie, use_container_width=True)

    with row1_c3:
        spotlight_dis = st.selectbox("Spotlight Disease Tracker", diseases_list, index=0)
        spot_df = fdf[fdf[disease_col] == spotlight_dis]
        spot_monthly = spot_df.groupby("Month_Name").size().reindex(
            ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], fill_value=0
        ).reset_index()
        spot_monthly.columns = ["Month", "Cases"]

        st.markdown(f"""
        <div class="highlight-banner">
            <div style="font-size:0.8rem; opacity:0.85; text-transform:uppercase;">Disease Spotlight</div>
            <div style="font-size:1.3rem; font-weight:700;">{spotlight_dis}</div>
            <div style="font-size:2.1rem; font-weight:800; margin-top:4px;">{len(spot_df):,} <span style="font-size:0.9rem; font-weight:400;">Total Patients</span></div>
        </div>
        """, unsafe_allow_html=True)
        fig_spark = px.bar(spot_monthly, x="Month", y="Cases", color_discrete_sequence=["#3B82F6"])
        fig_spark.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=10, r=10, t=15, b=10), height=175, xaxis_title="", yaxis_title="")
        st.plotly_chart(fig_spark, use_container_width=True)

    row2_c1, row2_c2 = st.columns(2)
    with row2_c1:
        month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        occ_df = fdf.groupby("Month_Name").size().reindex(month_order).dropna().reset_index()
        occ_df.columns = ["Month", "Admissions"]
        fig_occ = px.bar(
            occ_df, x="Month", y="Admissions",
            title="Monthly Hospital Load & Bed Occupancy Volume",
            color="Admissions", color_continuous_scale="Blues"
        )
        fig_occ.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=20, r=20, t=45, b=20), height=310)
        st.plotly_chart(fig_occ, use_container_width=True)

    with row2_c2:
        if age_col != "None" and stay_col != "None":
            fdf[age_col] = pd.to_numeric(fdf[age_col], errors="coerce")
            fdf["Age_Group"] = pd.cut(fdf[age_col], bins=[0, 18, 35, 50, 65, 100], labels=["0-18 (Pediatric)", "19-35 (Young Adult)", "36-50 (Adult)", "51-65 (Senior)", "65+ (Elderly)"])
            age_stay = fdf.groupby("Age_Group", observed=False)[stay_col].mean().reset_index()
            fig_age_bar = px.bar(
                age_stay, x=stay_col, y="Age_Group", orientation="h",
                title="Average Length of Stay by Age Group (Days)",
                color=stay_col, color_continuous_scale="Teal"
            )
            fig_age_bar.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=20, r=20, t=45, b=20), height=310)
            st.plotly_chart(fig_age_bar, use_container_width=True)
        else:
            dis_rank = fdf[disease_col].value_counts().reset_index()
            dis_rank.columns = ["Disease", "Cases"]
            fig_rank = px.bar(dis_rank, x="Cases", y="Disease", orientation="h", title="Case Volume by Disease", color="Cases", color_continuous_scale="Teal")
            fig_rank.update_layout(plot_bgcolor="white", paper_bgcolor="white", height=310)
            st.plotly_chart(fig_rank, use_container_width=True)

# TAB 2: PEAK SEASON & OUTBREAK MATRIX
with tab_season:
    s1, s2 = st.columns([2, 1])
    with s1:
        multi_line = fdf.groupby(["Year_Month", disease_col]).size().reset_index(name="Cases").sort_values("Year_Month")
        fig_multi = px.line(
            multi_line, x="Year_Month", y="Cases", color=disease_col, markers=True,
            title="Multi-Disease Seasonal Trajectory (Outbreak Detection)"
        )
        fig_multi.update_layout(plot_bgcolor="white", paper_bgcolor="white", hovermode="x unified")
        st.plotly_chart(fig_multi, use_container_width=True)

    with s2:
        season_bar = fdf.groupby(["Season", disease_col]).size().reset_index(name="Cases")
        fig_sbar = px.bar(
            season_bar, x="Season", y="Cases", color=disease_col, barmode="stack",
            title="Disease Mix by Season"
        )
        fig_sbar.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_sbar, use_container_width=True)

    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    heat = pd.crosstab(fdf[disease_col], fdf["Month_Name"])
    heat = heat[[m for m in month_order if m in heat.columns]]
    fig_heat = px.imshow(
        heat, text_auto=True, aspect="auto", color_continuous_scale="YlOrRd",
        title="Epidemiological Heatmap: Peak Outbreak Month by Disease"
    )
    fig_heat.update_layout(paper_bgcolor="white")
    st.plotly_chart(fig_heat, use_container_width=True)

# TAB 3: REGIONAL & GEO SURVEILLANCE
with tab_region:
    r1, r2 = st.columns(2)
    reg_group = fdf.groupby([region_col, disease_col]).size().reset_index(name="Cases")
    with r1:
        fig_rbar = px.bar(
            reg_group, x=region_col, y="Cases", color=disease_col, barmode="group",
            title="Regional Disease Comparison (Grouped)"
        )
        fig_rbar.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_rbar, use_container_width=True)
    with r2:
        fig_sun = px.sunburst(
            reg_group, path=[region_col, disease_col], values="Cases",
            title="Hierarchical Region → Disease Sunburst"
        )
        fig_sun.update_layout(paper_bgcolor="white")
        st.plotly_chart(fig_sun, use_container_width=True)

    st.markdown("### 📍 Regional Surveillance Scorecards")
    reg_table = fdf.groupby(region_col).agg(
        Total_Patients=(disease_col, "count"),
        Dominant_Disease=(disease_col, lambda x: x.mode()[0]),
        Peak_Outbreak_Season=("Season", lambda x: x.mode()[0]),
        Avg_Stay_Days=(stay_col, "mean") if stay_col != "None" else (disease_col, "count")
    ).reset_index().sort_values("Total_Patients", ascending=False)
    if stay_col != "None":
        reg_table["Avg_Stay_Days"] = reg_table["Avg_Stay_Days"].round(1)
    st.dataframe(reg_table, use_container_width=True, hide_index=True)

# TAB 4: DEPARTMENT, BED & FINANCIAL OPS
with tab_ops:
    o1, o2 = st.columns(2)
    with o1:
        if cost_col != "None":
            rev_dis = fdf.groupby(disease_col)[cost_col].agg(["sum", "mean"]).reset_index()
            rev_dis.columns = ["Disease", "Total_Revenue", "Avg_Bill"]
            fig_rev = px.bar(
                rev_dis.sort_values("Total_Revenue", ascending=False),
                x="Disease", y="Total_Revenue", color="Avg_Bill",
                title="Total Billing Revenue & Average Cost per Case by Disease",
                color_continuous_scale="Viridis"
            )
            fig_rev.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_rev, use_container_width=True)
        else:
            st.info("Map a Billing/Cost column in the sidebar to unlock financial analytics.")

    with o2:
        if outcome_col != "None":
            out_df = fdf.groupby([disease_col, outcome_col]).size().reset_index(name="Patients")
            fig_out = px.bar(
                out_df, x=disease_col, y="Patients", color=outcome_col, barmode="stack",
                title="Clinical Outcomes & Readmission Risk by Disease"
            )
            fig_out.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_out, use_container_width=True)
        else:
            st.info("Map an Outcome column in the sidebar to track discharge & ICU rates.")

# TAB 5: PATIENT DIRECTORY & EXPORT
with tab_records:
    st.markdown("### 🗂️ Recent Patient Admissions & Filtered Records")
    search_q = st.text_input("Search by Patient ID, Region, or Disease", "")
    view_df = fdf.copy()
    if search_q:
        mask = view_df.astype(str).apply(lambda col: col.str.contains(search_q, case=False, na=False)).any(axis=1)
        view_df = view_df[mask]

    st.dataframe(view_df.head(250), use_container_width=True, hide_index=True)

    c_exp1, c_exp2 = st.columns(2)
    with c_exp1:
        st.download_button(
            "⬇️ Download Filtered Dataset (CSV)",
            data=view_df.to_csv(index=False).encode("utf-8"),
            file_name="medpulse_filtered_report.csv",
            mime="text/csv"
        )
    with c_exp2:
        summary_txt = f"""MEDPULSE HEALTHCARE ANALYTICS REPORT
Generated Records: {len(fdf):,}
Primary Outbreak Disease: {top_disease} ({top_disease_count:,} cases)
Highest Burden Region: {top_region}
Peak Season: {peak_season}
Average Length of Stay: {avg_stay:.2f} days
Total Billing Volume: INR {total_rev:,.2f}
"""
        st.download_button(
            "📄 Download Executive Summary (.TXT)",
            data=summary_txt.encode("utf-8"),
            file_name="medpulse_executive_summary.txt",
            mime="text/plain"
        )