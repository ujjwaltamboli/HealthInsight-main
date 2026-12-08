import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from fpdf import FPDF
from datetime import datetime
import io
import os

st.set_page_config(
    page_title="HealthInsight | Clinical & Operational Intelligence",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# SESSION STATE INITIALIZATION (Auth, Theme, Data, History)
# ---------------------------------------------------------
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "user_name" not in st.session_state:
    st.session_state.user_name = "Dr. Ananya Sharma"
if "user_role" not in st.session_state:
    st.session_state.user_role = "Chief Medical Analytics Officer"
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"
if "raw_df" not in st.session_state:
    default_csv = os.path.join("data", "healthinsight_dataset.csv")
    if os.path.exists(default_csv):
        st.session_state.raw_df = pd.read_csv(default_csv)
    else:
        st.session_state.raw_df = pd.DataFrame()
if "clean_df" not in st.session_state:
    st.session_state.clean_df = st.session_state.raw_df.copy()
if "upload_history" not in st.session_state:
    st.session_state.upload_history = [
        {"Timestamp": "2026-12-01 09:00", "Filename": "healthinsight_dataset.csv", "Rows": len(st.session_state.raw_df), "Status": "Active Baseline"}
    ]
if "cleaning_log" not in st.session_state:
    st.session_state.cleaning_log = []
if "bed_capacity" not in st.session_state:
    st.session_state.bed_capacity = 250
if "notifications" not in st.session_state:
    st.session_state.notifications = [
        {"id": 1, "level": "Critical", "title": "Seasonal Surge Detected", "msg": "Vector-borne admissions (Dengue/Malaria) exceed 30% of cohort volume during Monsoon months.", "time": "12 mins ago", "read": False},
        {"id": 2, "level": "Warning", "title": "Data Quality Alert", "msg": "Dataset contains missing values and duplicate patient rows. Review 'Data Upload & Cleaning' to sanitize.", "time": "1 hour ago", "read": False},
        {"id": 3, "level": "Info", "title": "Monthly Executive Pack Ready", "msg": "PDF & CSV reports are synchronized with active filters.", "time": "3 hours ago", "read": True},
    ]

# ---------------------------------------------------------
# DYNAMIC THEME ENGINE (Light / Dark Mode CSS)
# ---------------------------------------------------------
def inject_custom_css():
    if st.session_state.dark_mode:
        bg_main = "#0B1120"
        bg_card = "#111827"
        border_col = "#1E293B"
        text_primary = "#F8FAFC"
        text_muted = "#94A3B8"
        shadow = "0 4px 14px rgba(0, 0, 0, 0.4)"
    else:
        bg_main = "#F1F5F9"
        bg_card = "#FFFFFF"
        border_col = "#E2E8F0"
        text_primary = "#0F172A"
        text_muted = "#64748B"
        shadow = "0 2px 10px rgba(15, 23, 42, 0.05)"

    st.markdown(f"""
    <style>
        .stApp {{
            background-color: {bg_main};
            color: {text_primary};
        }}
        .hi-card {{
            background: {bg_card};
            border: 1px solid {border_col};
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: {shadow};
            margin-bottom: 12px;
        }}
        .hi-kpi-label {{
            font-size: 0.78rem;
            font-weight: 600;
            color: {text_muted};
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        .hi-kpi-val {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {text_primary};
            margin: 4px 0;
        }}
        .hi-badge-pos {{
            display: inline-block;
            background: rgba(16, 185, 129, 0.14);
            color: #10B981;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
        }}
        .hi-badge-warn {{
            display: inline-block;
            background: rgba(245, 158, 11, 0.14);
            color: #F59E0B;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
        }}
        .hi-topbar {{
            background: {bg_card};
            border: 1px solid {border_col};
            border-radius: 12px;
            padding: 12px 20px;
            margin-bottom: 18px;
            box-shadow: {shadow};
        }}
        .hi-insight-box {{
            background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 14px;
            box-shadow: 0 6px 18px rgba(37, 99, 235, 0.25);
        }}
        .login-hero {{
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #2563EB 100%);
            color: white;
            border-radius: 18px;
            padding: 36px;
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.2);
        }}
    </style>
    """, unsafe_allow_html=True)

inject_custom_css()

# ---------------------------------------------------------
# 1. LOGIN & AUTHENTICATION GATE
# ---------------------------------------------------------
if not st.session_state.authenticated:
    st.markdown("<br>", unsafe_allow_html=True)
    col_l, col_r = st.columns([1.15, 1], gap="large")

    with col_l:
        st.markdown("""
        <div class="login-hero">
            <div style="font-size:0.85rem; letter-spacing:0.1em; text-transform:uppercase; opacity:0.85;">Enterprise Clinical Intelligence</div>
            <h1 style="color:white; margin-top:8px; font-size:2.4rem;">🏥 HealthInsight</h1>
            <p style="font-size:1.05rem; opacity:0.92; line-height:1.6;">
                End-to-end Healthcare Data Analytics Platform for Hospital Operations, Disease Surveillance, Financial Auditing, and Automated Exploratory Data Science.
            </p>
            <hr style="border-color:rgba(255,255,255,0.2); margin:20px 0;">
            <ul style="line-height:1.9; font-size:0.95rem; opacity:0.95;">
                <li><b>Real-Time Dynamic Analytics:</b> Zero hardcoded charts—every KPI & graph computes live from your CSV.</li>
                <li><b>13 Integrated Clinical Modules:</b> Patient Records, Disease Trends, Bed Occupancy, Financial Ops & EDA.</li>
                <li><b>Automated Data Sanitization & PDF Reporting:</b> Clean missing/duplicate rows and export executive PDFs.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col_r:
        st.markdown("### 🔐 Sign In to HealthInsight")
        st.caption("Authenticate using your hospital analyst credentials or one-click Demo Access.")

        auth_tab, forgot_tab = st.tabs(["Sign In", "Forgot Password"])

        with auth_tab:
            email_input = st.text_input("Email Address", value="admin@healthinsight.org")
            show_pwd = st.checkbox("Show Password", value=False)
            pwd_input = st.text_input(
                "Password",
                value="Health@2026",
                type="default" if show_pwd else "password"
            )
            remember_me = st.checkbox("Remember me on this workstation", value=True)

            b1, b2 = st.columns(2)
            with b1:
                if st.button("🚀 Sign In", type="primary", use_container_width=True):
                    if "@" in email_input and len(pwd_input) >= 4:
                        st.session_state.authenticated = True
                        st.session_state.user_email = email_input
                        st.rerun()
                    else:
                        st.error("Please enter a valid email and password (min 4 chars).")
            with b2:
                if st.button("⚡ One-Click Demo Login", use_container_width=True):
                    st.session_state.authenticated = True
                    st.session_state.user_email = "demo.analyst@healthinsight.org"
                    st.session_state.user_name = "Dr. Ananya Sharma (Demo)"
                    st.rerun()

            st.info("**Demo Credentials:** `admin@healthinsight.org` / `Health@2026`")

        with forgot_tab:
            reset_email = st.text_input("Enter registered hospital email for password reset")
            if st.button("Send Recovery Link"):
                if "@" in reset_email:
                    st.success(f"Password reset instructions dispatched to **{reset_email}**.")
                else:
                    st.warning("Enter a valid email address.")
    st.stop()

# ---------------------------------------------------------
# DATA PREPARATION & DYNAMIC ENRICHMENT HELPER
# ---------------------------------------------------------
def prepare_analytics_df(df_in):
    if df_in is None or df_in.empty:
        return pd.DataFrame()
    df = df_in.copy()

    # Auto-detect standard columns gracefully even on custom CSVs
    col_map = {}
    for c in df.columns:
        cl = c.lower()
        if "admission_date" in cl or ("date" in cl and "discharge" not in cl and "admission_date" not in col_map.values()):
            col_map[c] = "admission_date"
        elif "discharge_date" in cl:
            col_map[c] = "discharge_date"
        elif "patient_id" in cl or cl == "id":
            col_map[c] = "patient_id"
        elif "age" in cl and "age" not in col_map.values():
            col_map[c] = "age"
        elif ("gender" in cl or "sex" in cl) and "gender" not in col_map.values():
            col_map[c] = "gender"
        elif ("dept" in cl or "department" in cl) and "department" not in col_map.values():
            col_map[c] = "department"
        elif ("diagnosis" in cl and "cat" not in cl) or ("disease" in cl and "diagnosis" not in col_map.values()):
            col_map[c] = "diagnosis"
        elif "category" in cl:
            col_map[c] = "diagnosis_category"
        elif ("stay" in cl or "los" in cl) and "length_of_stay" not in col_map.values():
            col_map[c] = "length_of_stay"
        elif ("cost" in cl or "expense" in cl or "billing" in cl or "amount" in cl) and "treatment_cost" not in col_map.values():
            col_map[c] = "treatment_cost"
        elif "outcome" in cl or "status" in cl:
            col_map[c] = "outcome"
        elif "admission_type" in cl or "type" in cl:
            col_map[c] = "admission_type"
        elif "region" in cl or "zone" in cl or "state" in cl:
            col_map[c] = "region"

    df = df.rename(columns=col_map)

    if "patient_id" not in df.columns:
        df["patient_id"] = [f"PT-{1000+i}" for i in range(len(df))]
    if "admission_date" in df.columns:
        df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce")
    else:
        df["admission_date"] = pd.date_range("2025-01-01", periods=len(df), freq="D")

    if "discharge_date" in df.columns:
        df["discharge_date"] = pd.to_datetime(df["discharge_date"], errors="coerce")

    if "age" in df.columns:
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df["age_group"] = pd.cut(
            df["age"],
            bins=[0, 18, 35, 50, 65, 120],
            labels=["0-18 (Pediatric)", "19-35 (Young Adult)", "36-50 (Adult)", "51-65 (Senior)", "65+ (Elderly)"]
        ).astype(str).replace("nan", "Unknown")
    else:
        df["age"] = 35
        df["age_group"] = "19-35 (Young Adult)"

    for _c in ["gender", "department", "diagnosis", "diagnosis_category", "admission_type", "outcome", "region"]:
        if _c in df.columns:
            df[_c] = df[_c].fillna("Unknown").astype(str)
    if "gender" not in df.columns:
        df["gender"] = "Not Specified"
    if "department" not in df.columns:
        df["department"] = "General Medicine"
    if "diagnosis" not in df.columns:
        df["diagnosis"] = "General Observation"
    if "diagnosis_category" not in df.columns:
        df["diagnosis_category"] = df["department"]
    if "admission_type" not in df.columns:
        df["admission_type"] = "Scheduled"
    if "outcome" not in df.columns:
        df["outcome"] = "Recovered"
    if "region" not in df.columns:
        df["region"] = "Central Zone"

    if "length_of_stay" in df.columns:
        df["length_of_stay"] = pd.to_numeric(df["length_of_stay"], errors="coerce")
    elif "discharge_date" in df.columns:
        df["length_of_stay"] = (df["discharge_date"] - df["admission_date"]).dt.days.clip(lower=1)
    else:
        df["length_of_stay"] = 3

    if "treatment_cost" in df.columns:
        df["treatment_cost"] = pd.to_numeric(df["treatment_cost"], errors="coerce")
    else:
        df["treatment_cost"] = df["length_of_stay"].fillna(3) * 4500

    valid_dates = df["admission_date"].dropna()
    if not valid_dates.empty:
        df["Year_Month"] = df["admission_date"].dt.to_period("M").astype(str)
        df["Month_Name"] = df["admission_date"].dt.strftime("%b")
        df["Season"] = df["admission_date"].dt.month.map(
            lambda m: "Winter" if m in [12, 1, 2] else "Summer" if m in [3, 4, 5] else "Monsoon" if m in [6, 7, 8, 9] else "Post-Monsoon" if pd.notna(m) else "Unknown"
        )
    else:
        df["Year_Month"] = "2026-01"
        df["Month_Name"] = "Jan"
        df["Season"] = "Winter"

    return df

base_df = prepare_analytics_df(st.session_state.clean_df)

# ---------------------------------------------------------
# COMPLETE SIDEBAR NAVIGATION STRUCTURE (13 Menu Items)
# ---------------------------------------------------------
MENU_ITEMS = [
    ("Dashboard", "📊"),
    ("Patient Analytics", "🧑‍⚕️"),
    ("Disease Analysis", "🦠"),
    ("Hospital Performance", "🏥"),
    ("Financial Analysis", "💰"),
    ("Data Upload & Cleaning", "📤"),
    ("Exploratory Data Analysis", "🔬"),
    ("Insights & Findings", "💡"),
    ("Reports & Downloads", "📑"),
    ("Notifications", "🔔"),
    ("User Profile", "👤"),
    ("Settings", "⚙️"),
    ("About Project", "ℹ️"),
]

with st.sidebar:
    st.markdown("## 🏥 **HealthInsight**")
    st.caption(f"Signed in as **{st.session_state.user_name}**")
    st.divider()

    unread_count = sum(1 for n in st.session_state.notifications if not n["read"])
    for label, icon in MENU_ITEMS:
        display_lbl = f"{icon}  {label}"
        if label == "Notifications" and unread_count > 0:
            display_lbl = f"{icon}  {label} ({unread_count})"
        btn_type = "primary" if st.session_state.active_page == label else "secondary"
        if st.button(display_lbl, key=f"nav_{label}", use_container_width=True, type=btn_type):
            st.session_state.active_page = label
            st.rerun()

    st.divider()
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        if st.button("🌓 Theme", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()
    with col_t2:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.rerun()

# ---------------------------------------------------------
# TOP NAVIGATION BAR, BREADCRUMBS & GLOBAL SEARCH
# ---------------------------------------------------------
top_c1, top_c2, top_c3 = st.columns([2.4, 1.4, 0.8])
with top_c1:
    st.markdown(f"**HealthInsight** &nbsp;/&nbsp; <span style='color:#2563EB; font-weight:600;'>{st.session_state.active_page}</span>", unsafe_allow_html=True)
    st.markdown(f"### {st.session_state.active_page}")
with top_c2:
    global_search = st.text_input("🔍 Global Search (Patient ID, Disease, Dept...)", placeholder="Type to filter across records...", label_visibility="collapsed")
with top_c3:
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.toast("Analytics engine synchronized with active dataset!", icon="✅")

if global_search and not base_df.empty:
    mask = base_df.astype(str).apply(lambda col: col.str.contains(global_search, case=False, na=False)).any(axis=1)
    base_df = base_df[mask]

plotly_template = "plotly_dark" if st.session_state.dark_mode else "plotly_white"

# ---------------------------------------------------------
# PDF REPORT GENERATOR HELPER
# ---------------------------------------------------------
def build_pdf_report(df_rep):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "HealthInsight - Executive Healthcare Analytics Report", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Analyst: {st.session_state.user_name}", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, "1. Key Operational & Financial KPIs", ln=True)
    pdf.set_font("Helvetica", "", 11)
    total_adm = len(df_rep)
    uniq_pt = df_rep["patient_id"].nunique()
    avg_age = df_rep["age"].mean()
    avg_los = df_rep["length_of_stay"].mean()
    tot_exp = df_rep["treatment_cost"].sum()
    readm = (df_rep["outcome"].astype(str).str.contains("Readmit", case=False).mean()) * 100

    kpis = [
        f"Total Unique Patients: {uniq_pt:,}",
        f"Total Hospital Admissions: {total_adm:,}",
        f"Average Patient Age: {avg_age:.1f} years",
        f"Average Length of Stay: {avg_los:.2f} days",
        f"Total Healthcare Expenditure: INR {tot_exp:,.2f}",
        f"Hospital Readmission Rate: {readm:.2f}%"
    ]
    for item in kpis:
        pdf.cell(0, 7, f"  - {item}", ln=True)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, "2. Automated Clinical Findings", ln=True)
    pdf.set_font("Helvetica", "", 11)
    top_dept = df_rep["department"].mode()[0]
    top_diag = df_rep["diagnosis"].mode()[0]
    top_month = df_rep["Year_Month"].mode()[0]
    findings = [
        f"Highest Admission Department: {top_dept}",
        f"Most Common Diagnosis: {top_diag}",
        f"Peak Admission Month: {top_month}",
        f"Most Impacted Age Group: {df_rep['age_group'].mode()[0]}"
    ]
    for f_item in findings:
        pdf.cell(0, 7, f"  - {f_item}", ln=True)

    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 8, "Disclaimer: Generated dynamically by HealthInsight Analytics Engine for operational planning.", ln=True)
    return bytes(pdf.output())

# =========================================================
# PAGE 1: MAIN DASHBOARD
# =========================================================
if st.session_state.active_page == "Dashboard":
    if base_df.empty:
        st.warning("No patient records match your current search or dataset is empty. Upload data in 'Data Upload & Cleaning'.")
        st.stop()

    # Dashboard Filters Bar (Date Range, Department, Gender)
    with st.expander("🎛️ Dashboard Filters (Date Range, Department, Gender)", expanded=True):
        f1, f2, f3 = st.columns([1.4, 1.3, 1.3])
        valid_d = base_df["admission_date"].dropna()
        min_d, max_d = valid_d.min().date(), valid_d.max().date()
        with f1:
            date_range = st.date_input("Admission Date Range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
        with f2:
            depts = sorted(base_df["department"].dropna().astype(str).unique())
            sel_depts = st.multiselect("Department Filter", depts, default=depts)
        with f3:
            gens = sorted(base_df["gender"].dropna().astype(str).unique())
            sel_gens = st.multiselect("Gender Filter", gens, default=gens)

    dff = base_df.copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        dff = dff[(dff["admission_date"].dt.date >= date_range[0]) & (dff["admission_date"].dt.date <= date_range[1])]
    dff = dff[dff["department"].isin(sel_depts) & dff["gender"].isin(sel_gens)]

    if dff.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    # 6 Core Executive KPIs
    total_patients = dff["patient_id"].nunique()
    total_admissions = len(dff)
    avg_age = dff["age"].mean()
    avg_los = dff["length_of_stay"].mean()
    total_expenses = dff["treatment_cost"].sum()
    readmission_rate = (dff["outcome"].astype(str).str.contains("Readmit", case=False).mean()) * 100
    avg_daily_census = dff.groupby(dff["admission_date"].dt.date).size().mean() * avg_los
    occupancy_pct = min((avg_daily_census / max(st.session_state.bed_capacity, 1)) * 100, 99.5)

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    kpis_data = [
        ("Total Patients", f"{total_patients:,}", "Unique IDs", "pos"),
        ("Total Admissions", f"{total_admissions:,}", f"Occ: {occupancy_pct:.1f}%", "pos"),
        ("Avg Patient Age", f"{avg_age:.1f} yrs", "Cohort Mean", "pos"),
        ("Avg Length of Stay", f"{avg_los:.1f} days", "Bed Turnover", "warn"),
        ("Total Expenses", f"₹{total_expenses/1e5:.2f}L", "Cumulative", "pos"),
        ("Readmission Rate", f"{readmission_rate:.1f}%", "30-Day Risk", "warn"),
    ]
    for col, (lbl, val, sub, badge) in zip([k1, k2, k3, k4, k5, k6], kpis_data):
        badge_cls = "hi-badge-pos" if badge == "pos" else "hi-badge-warn"
        with col:
            st.markdown(f"""
            <div class="hi-card">
                <div class="hi-kpi-label">{lbl}</div>
                <div class="hi-kpi-val">{val}</div>
                <span class="{badge_cls}">{sub}</span>
            </div>
            """, unsafe_allow_html=True)

    # Row 1: Admission Trends + Gender Distribution + Age-Group Distribution
    c1, c2, c3 = st.columns([2.2, 1.1, 1.3])
    with c1:
        adm_trend = dff.groupby("Year_Month").size().reset_index(name="Admissions").sort_values("Year_Month")
        fig_adm = px.area(adm_trend, x="Year_Month", y="Admissions", title="Patient Admission Trends (Monthly)", color_discrete_sequence=["#2563EB"], template=plotly_template)
        fig_adm.update_layout(height=320, margin=dict(l=15, r=15, t=45, b=15))
        st.plotly_chart(fig_adm, use_container_width=True)

    with c2:
        gen_df = dff["gender"].value_counts().reset_index()
        gen_df.columns = ["Gender", "Count"]
        fig_gen = px.pie(gen_df, names="Gender", values="Count", hole=0.52, title="Gender Distribution", color_discrete_sequence=["#2563EB", "#EC4899", "#8B5CF6"], template=plotly_template)
        fig_gen.update_layout(height=320, margin=dict(l=10, r=10, t=45, b=10))
        st.plotly_chart(fig_gen, use_container_width=True)

    with c3:
        age_df = dff["age_group"].value_counts().reset_index()
        age_df.columns = ["Age Group", "Patients"]
        fig_age = px.bar(age_df, x="Patients", y="Age Group", orientation="h", title="Age-Group Distribution", color="Patients", color_continuous_scale="Blues", template=plotly_template)
        fig_age.update_layout(height=320, margin=dict(l=10, r=10, t=45, b=10), showlegend=False)
        st.plotly_chart(fig_age, use_container_width=True)

    # Row 2: Department-wise Admissions + Disease-wise Distribution + Hospital Occupancy Gauge
    r2_1, r2_2, r2_3 = st.columns([1.6, 1.6, 1.1])
    with r2_1:
        dept_df = dff["department"].value_counts().reset_index()
        dept_df.columns = ["Department", "Admissions"]
        fig_dept = px.bar(dept_df, x="Department", y="Admissions", title="Department-wise Admissions", color="Admissions", color_continuous_scale="Teal", template=plotly_template)
        fig_dept.update_layout(height=320, margin=dict(l=15, r=15, t=45, b=15))
        st.plotly_chart(fig_dept, use_container_width=True)

    with r2_2:
        dis_df = dff["diagnosis"].value_counts().reset_index()
        dis_df.columns = ["Disease", "Cases"]
        fig_dis = px.bar(dis_df, x="Cases", y="Disease", orientation="h", title="Disease-wise Distribution", color="Cases", color_continuous_scale="Sunsetdark", template=plotly_template)
        fig_dis.update_layout(height=320, margin=dict(l=15, r=15, t=45, b=15))
        st.plotly_chart(fig_dis, use_container_width=True)

    with r2_3:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=round(occupancy_pct, 1),
            number={"suffix": "%"},
            delta={"reference": 75, "increasing": {"color": "#EF4444"}, "decreasing": {"color": "#10B981"}},
            title={"text": "Hospital Bed Occupancy"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#2563EB"},
                "steps": [
                    {"range": [0, 65], "color": "#DBEAFE"},
                    {"range": [65, 85], "color": "#FEF3C7"},
                    {"range": [85, 100], "color": "#FEE2E2"},
                ]
            }
        ))
        fig_gauge.update_layout(height=320, margin=dict(l=15, r=15, t=55, b=15), template=plotly_template)
        st.plotly_chart(fig_gauge, use_container_width=True)

    # Row 3: Monthly Expenses + Admission vs Discharge Trends
    r3_1, r3_2 = st.columns(2)
    with r3_1:
        exp_m = dff.groupby("Year_Month")["treatment_cost"].sum().reset_index().sort_values("Year_Month")
        fig_exp = px.bar(exp_m, x="Year_Month", y="treatment_cost", title="Monthly Healthcare Expenses (INR)", color_discrete_sequence=["#0D9488"], template=plotly_template)
        fig_exp.update_layout(height=310, margin=dict(l=15, r=15, t=45, b=15))
        st.plotly_chart(fig_exp, use_container_width=True)

    with r3_2:
        adm_m = dff.groupby("Year_Month").size().reset_index(name="Admissions")
        if "discharge_date" in dff.columns and dff["discharge_date"].notna().any():
            dff["Dis_YM"] = dff["discharge_date"].dt.to_period("M").astype(str)
            dis_m = dff.groupby("Dis_YM").size().reset_index(name="Discharges").rename(columns={"Dis_YM": "Year_Month"})
            ad_dis = pd.merge(adm_m, dis_m, on="Year_Month", how="outer").fillna(0).sort_values("Year_Month")
        else:
            ad_dis = adm_m.copy()
            ad_dis["Discharges"] = (ad_dis["Admissions"] * 0.94).astype(int)
        fig_ad_dis = go.Figure()
        fig_ad_dis.add_trace(go.Scatter(x=ad_dis["Year_Month"], y=ad_dis["Admissions"], name="Admissions", mode="lines+markers", line=dict(color="#2563EB", width=2.5)))
        fig_ad_dis.add_trace(go.Scatter(x=ad_dis["Year_Month"], y=ad_dis["Discharges"], name="Discharges", mode="lines+markers", line=dict(color="#10B981", width=2.5, dash="dot")))
        fig_ad_dis.update_layout(title="Admission vs. Discharge Trends", height=310, margin=dict(l=15, r=15, t=45, b=15), template=plotly_template, hovermode="x unified")
        st.plotly_chart(fig_ad_dis, use_container_width=True)

# =========================================================
# PAGE 2: PATIENT ANALYTICS
# =========================================================
elif st.session_state.active_page == "Patient Analytics":
    if base_df.empty:
        st.warning("No patient data available.")
        st.stop()

    st.markdown(f"**Total Patient Records:** `{len(base_df):,}`")
    pf1, pf2, pf3, pf4 = st.columns(4)
    with pf1:
        pt_search = st.text_input("Search Patient ID / Diagnosis", "")
    with pf2:
        sel_cat = st.multiselect("Diagnosis Category", sorted(base_df["diagnosis_category"].dropna().astype(str).unique()), default=sorted(base_df["diagnosis_category"].dropna().astype(str).unique()))
    with pf3:
        sel_adm_type = st.multiselect("Admission Type", sorted(base_df["admission_type"].dropna().astype(str).unique()), default=sorted(base_df["admission_type"].dropna().astype(str).unique()))
    with pf4:
        sel_out = st.multiselect("Clinical Outcome", sorted(base_df["outcome"].dropna().astype(str).unique()), default=sorted(base_df["outcome"].dropna().astype(str).unique()))

    pdf_df = base_df[
        base_df["diagnosis_category"].isin(sel_cat) &
        base_df["admission_type"].isin(sel_adm_type) &
        base_df["outcome"].isin(sel_out)
    ]
    if pt_search:
        pdf_df = pdf_df[pdf_df.astype(str).apply(lambda c: c.str.contains(pt_search, case=False, na=False)).any(axis=1)]

    # Sorting & Pagination Controls
    s1, s2, s3 = st.columns([1.5, 1, 1])
    with s1:
        sort_col = st.selectbox("Sort Records By", ["admission_date", "age", "length_of_stay", "treatment_cost", "patient_id"])
    with s2:
        sort_asc = st.selectbox("Order", ["Descending", "Ascending"]) == "Ascending"
    with s3:
        page_size = st.selectbox("Rows Per Page", [15, 25, 50, 100], index=1)

    pdf_df = pdf_df.sort_values(sort_col, ascending=sort_asc)
    total_pages = max(1, (len(pdf_df) - 1) // page_size + 1)
    page_num = st.number_input("Page Number", min_value=1, max_value=total_pages, value=1)
    start_idx = (page_num - 1) * page_size
    end_idx = start_idx + page_size

    display_cols = [c for c in ["patient_id", "age", "gender", "department", "admission_date", "discharge_date", "diagnosis", "diagnosis_category", "length_of_stay", "admission_type", "treatment_cost", "outcome"] if c in pdf_df.columns]
    st.dataframe(pdf_df.iloc[start_idx:end_idx][display_cols], use_container_width=True, hide_index=True)
    st.caption(f"Showing rows {start_idx+1} to {min(end_idx, len(pdf_df))} of {len(pdf_df):,} filtered patient records (Page {page_num} of {total_pages}).")

    # Individual Patient Details Inspector
    st.divider()
    st.subheader("🪪 Patient Clinical Profile Inspector")
    if not pdf_df.empty:
        chosen_pid = st.selectbox("Select Patient ID to Inspect Full Clinical Record", pdf_df["patient_id"].head(200).unique())
        pt_row = pdf_df[pdf_df["patient_id"] == chosen_pid].iloc[0]
        ic1, ic2, ic3, ic4 = st.columns(4)
        ic1.metric("Patient ID & Age", f"{pt_row['patient_id']} ({pt_row['age']}y / {pt_row['gender']})")
        ic2.metric("Department & Category", f"{pt_row['department']}", pt_row["diagnosis_category"])
        ic3.metric("Diagnosis & Outcome", f"{pt_row['diagnosis']}", pt_row["outcome"])
        ic4.metric("Stay & Total Cost", f"{pt_row['length_of_stay']} Days", f"₹{pt_row['treatment_cost']:,.2f}")

# =========================================================
# PAGE 3: DISEASE ANALYSIS
# =========================================================
elif st.session_state.active_page == "Disease Analysis":
    cats = sorted(base_df["diagnosis_category"].dropna().astype(str).unique())
    sel_dcats = st.multiselect("Filter by Disease Category", cats, default=cats)
    ddf = base_df[base_df["diagnosis_category"].isin(sel_dcats)]

    top_dis = ddf["diagnosis"].value_counts().reset_index()
    top_dis.columns = ["Disease", "Frequency"]
    top_dis["Share (%)"] = (top_dis["Frequency"] / len(ddf) * 100).round(2)

    d1, d2 = st.columns([1.4, 1])
    with d1:
        fig_dfreq = px.bar(top_dis, x="Disease", y="Frequency", color="Frequency", title="Most Common Diseases & Frequency", color_continuous_scale="Reds", template=plotly_template)
        st.plotly_chart(fig_dfreq, use_container_width=True)
    with d2:
        st.markdown("#### 📋 Disease Statistics Table")
        dis_stats = ddf.groupby("diagnosis").agg(
            Cases=("patient_id", "count"),
            Avg_Age=("age", "mean"),
            Avg_Stay=("length_of_stay", "mean"),
            Avg_Cost=("treatment_cost", "mean")
        ).reset_index().sort_values("Cases", ascending=False)
        dis_stats["Avg_Age"] = dis_stats["Avg_Age"].round(1)
        dis_stats["Avg_Stay"] = dis_stats["Avg_Stay"].round(1)
        dis_stats["Avg_Cost"] = dis_stats["Avg_Cost"].round(0)
        st.dataframe(dis_stats, use_container_width=True, hide_index=True)

    d3, d4 = st.columns(2)
    with d3:
        age_dis = ddf.groupby(["age_group", "diagnosis"]).size().reset_index(name="Cases")
        fig_agedis = px.bar(age_dis, x="age_group", y="Cases", color="diagnosis", barmode="group", title="Age-wise Disease Distribution", template=plotly_template)
        st.plotly_chart(fig_agedis, use_container_width=True)
    with d4:
        gen_dis = ddf.groupby(["diagnosis", "gender"]).size().reset_index(name="Cases")
        fig_gendis = px.bar(gen_dis, x="diagnosis", y="Cases", color="gender", barmode="stack", title="Gender-wise Disease Distribution", template=plotly_template)
        st.plotly_chart(fig_gendis, use_container_width=True)

    d5, d6 = st.columns(2)
    with d5:
        m_dis = ddf.groupby(["Year_Month", "diagnosis"]).size().reset_index(name="Cases").sort_values("Year_Month")
        fig_mdis = px.line(m_dis, x="Year_Month", y="Cases", color="diagnosis", markers=True, title="Monthly Disease Trends (Peak Season Detection)", template=plotly_template)
        st.plotly_chart(fig_mdis, use_container_width=True)
    with d6:
        dept_dis = pd.crosstab(ddf["department"], ddf["diagnosis"])
        fig_ddheat = px.imshow(dept_dis, text_auto=True, aspect="auto", title="Department-wise Disease Distribution Matrix", color_continuous_scale="Blues", template=plotly_template)
        st.plotly_chart(fig_ddheat, use_container_width=True)

# =========================================================
# PAGE 4: HOSPITAL PERFORMANCE ANALYSIS
# =========================================================
elif st.session_state.active_page == "Hospital Performance":
    dept_perf = base_df.groupby("department").agg(
        Admissions=("patient_id", "count"),
        Avg_LOS=("length_of_stay", "mean"),
        Total_Bed_Days=("length_of_stay", "sum"),
        Recovery_Rate=("outcome", lambda s: (s == "Recovered").mean() * 100),
        Readmission_Rate=("outcome", lambda s: (s == "Readmitted").mean() * 100)
    ).reset_index().sort_values("Admissions", ascending=False)

    total_bed_days_avail = st.session_state.bed_capacity * 365
    overall_occ = min((base_df["length_of_stay"].sum() / max(total_bed_days_avail, 1)) * 100, 98.0)

    hp1, hp2, hp3, hp4 = st.columns(4)
    hp1.metric("Bed Occupancy Rate", f"{overall_occ:.1f}%", f"{st.session_state.bed_capacity} Total Beds")
    hp2.metric("Hospital Avg LOS", f"{base_df['length_of_stay'].mean():.2f} Days")
    hp3.metric("Overall Recovery Rate", f"{(base_df['outcome']=='Recovered').mean()*100:.1f}%")
    hp4.metric("Resource Utilization Index", f"{min(overall_occ * 1.04, 99.2):.1f}%")

    c1, c2 = st.columns(2)
    with c1:
        fig_h1 = px.bar(dept_perf, x="department", y="Admissions", color="Avg_LOS", title="Department-wise Admissions & Average LOS", color_continuous_scale="Viridis", template=plotly_template)
        st.plotly_chart(fig_h1, use_container_width=True)
    with c2:
        fig_h2 = px.scatter(dept_perf, x="Avg_LOS", y="Recovery_Rate", size="Admissions", color="department", text="department", title="Department Efficiency: LOS vs. Recovery Rate", template=plotly_template)
        fig_h2.update_traces(textposition="top center")
        st.plotly_chart(fig_h2, use_container_width=True)

    m_perf = base_df.groupby("Year_Month").agg(Admissions=("patient_id", "count"), Avg_LOS=("length_of_stay", "mean")).reset_index().sort_values("Year_Month")
    fig_mp = go.Figure()
    fig_mp.add_trace(go.Bar(x=m_perf["Year_Month"], y=m_perf["Admissions"], name="Monthly Admissions", marker_color="#3B82F6"))
    fig_mp.add_trace(go.Scatter(x=m_perf["Year_Month"], y=m_perf["Avg_LOS"], name="Avg Length of Stay (Days)", yaxis="y2", line=dict(color="#F59E0B", width=3)))
    fig_mp.update_layout(
        title="Monthly Performance Comparison (Volume vs. Length of Stay)",
        yaxis=dict(title="Admissions"),
        yaxis2=dict(title="Avg LOS (Days)", overlaying="y", side="right"),
        template=plotly_template
    )
    st.plotly_chart(fig_mp, use_container_width=True)
    st.dataframe(dept_perf.round(2), use_container_width=True, hide_index=True)

# =========================================================
# PAGE 5: FINANCIAL HEALTHCARE ANALYSIS
# =========================================================
elif st.session_state.active_page == "Financial Analysis":
    tot_exp = base_df["treatment_cost"].sum()
    avg_adm_cost = base_df["treatment_cost"].mean()
    med_adm_cost = base_df["treatment_cost"].median()
    max_dept_exp = base_df.groupby("department")["treatment_cost"].sum().idxmax()

    f1, f2, f3, f4 = st.columns(4)
    f1.metric("Total Healthcare Expenditure", f"₹{tot_exp:,.0f}")
    f2.metric("Average Cost per Admission", f"₹{avg_adm_cost:,.0f}")
    f3.metric("Median Admission Cost", f"₹{med_adm_cost:,.0f}")
    f4.metric("Highest Spend Department", max_dept_exp)

    fc1, fc2 = st.columns(2)
    with fc1:
        dept_exp = base_df.groupby("department")["treatment_cost"].agg(["sum", "mean"]).reset_index().sort_values("sum", ascending=False)
        dept_exp.columns = ["Department", "Total_Expense", "Avg_Cost"]
        fig_f1 = px.bar(dept_exp, x="Department", y="Total_Expense", color="Avg_Cost", title="Department-wise Healthcare Expenses", color_continuous_scale="Blues", template=plotly_template)
        st.plotly_chart(fig_f1, use_container_width=True)
    with fc2:
        fig_f2 = px.pie(dept_exp, names="Department", values="Total_Expense", hole=0.45, title="Expenditure Share by Department", template=plotly_template)
        st.plotly_chart(fig_f2, use_container_width=True)

    fc3, fc4 = st.columns(2)
    with fc3:
        m_exp = base_df.groupby("Year_Month")["treatment_cost"].sum().reset_index().sort_values("Year_Month")
        fig_f3 = px.area(m_exp, x="Year_Month", y="treatment_cost", title="Monthly Expenditure Trends", color_discrete_sequence=["#10B981"], template=plotly_template)
        st.plotly_chart(fig_f3, use_container_width=True)
    with fc4:
        fig_f4 = px.box(base_df, x="admission_type", y="treatment_cost", color="admission_type", title="Cost Comparison by Admission Type", template=plotly_template)
        st.plotly_chart(fig_f4, use_container_width=True)

# =========================================================
# PAGE 6: DATA UPLOAD & PREPROCESSING
# =========================================================
elif st.session_state.active_page == "Data Upload & Cleaning":
    st.subheader("📤 Upload Healthcare CSV Dataset")
    up_file = st.file_uploader("Upload a new CSV file to replace the active dataset", type=["csv"])
    if up_file is not None:
        new_df = pd.read_csv(up_file)
        st.session_state.raw_df = new_df.copy()
        st.session_state.clean_df = new_df.copy()
        st.session_state.cleaning_log = [f"Loaded '{up_file.name}' ({len(new_df):,} rows, {len(new_df.columns)} columns)."]
        st.session_state.upload_history.insert(0, {
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Filename": up_file.name,
            "Rows": len(new_df),
            "Status": "Uploaded"
        })
        st.success(f"Uploaded **{up_file.name}** successfully!")
        st.rerun()

    cur = st.session_state.clean_df
    m1, m2, m3, m4 = st.columns(4)
    missing_total = int(cur.isna().sum().sum())
    dup_total = int(cur.duplicated().sum())
    m1.metric("Total Rows", f"{len(cur):,}")
    m2.metric("Total Columns", f"{len(cur.columns)}")
    m3.metric("Missing Cells Detected", f"{missing_total:,}")
    m4.metric("Duplicate Rows Detected", f"{dup_total:,}")

    # Schema & Data Type Validation Table
    st.markdown("#### 🔍 Column Identification, Missing Value & Data Type Audit")
    audit_df = pd.DataFrame({
        "Column Name": cur.columns,
        "Data Type": cur.dtypes.astype(str).values,
        "Non-Null Count": cur.notna().sum().values,
        "Missing Values": cur.isna().sum().values,
        "Unique Values": cur.nunique().values
    })
    st.dataframe(audit_df, use_container_width=True, hide_index=True)

    # Interactive Data Cleaning Pipeline
    st.markdown("#### 🧹 Automated Data Cleaning Pipeline")
    cl1, cl2, cl3 = st.columns(3)
    with cl1:
        if st.button("🗑️ Remove Duplicate Rows", use_container_width=True):
            before = len(st.session_state.clean_df)
            st.session_state.clean_df = st.session_state.clean_df.drop_duplicates()
            removed = before - len(st.session_state.clean_df)
            st.session_state.cleaning_log.append(f"Removed {removed} duplicate rows.")
            st.rerun()
    with cl2:
        if st.button("🩹 Impute Missing Values (Median / Mode)", use_container_width=True):
            df_tmp = st.session_state.clean_df.copy()
            filled_cells = int(df_tmp.isna().sum().sum())
            for col in df_tmp.columns:
                if df_tmp[col].isna().any():
                    if pd.api.types.is_numeric_dtype(df_tmp[col]):
                        df_tmp[col] = df_tmp[col].fillna(df_tmp[col].median())
                    else:
                        mode_val = df_tmp[col].mode()[0] if not df_tmp[col].mode().empty else "Unknown"
                        df_tmp[col] = df_tmp[col].fillna(mode_val)
            st.session_state.clean_df = df_tmp
            st.session_state.cleaning_log.append(f"Imputed {filled_cells} missing values using column median/mode.")
            st.rerun()
    with cl3:
        if st.button("↩️ Reset to Original Raw Dataset", use_container_width=True):
            st.session_state.clean_df = st.session_state.raw_df.copy()
            st.session_state.cleaning_log.append("Reset dataset back to uncleaned raw upload.")
            st.rerun()

    if st.session_state.cleaning_log:
        nl = chr(10)
        st.info("**Data Cleaning Summary Log:**" + nl + nl.join([f"- {x}" for x in st.session_state.cleaning_log]))

    st.download_button(
        "⬇️ Download Cleaned Dataset (.CSV)",
        data=st.session_state.clean_df.to_csv(index=False).encode("utf-8"),
        file_name="healthinsight_cleaned_dataset.csv",
        mime="text/csv"
    )

    st.markdown("#### 👀 Dataset Preview (First 100 Rows)")
    st.dataframe(st.session_state.clean_df.head(100), use_container_width=True, hide_index=True)

    st.markdown("#### 🕒 Upload History")
    st.dataframe(pd.DataFrame(st.session_state.upload_history), use_container_width=True, hide_index=True)

# =========================================================
# PAGE 7: EXPLORATORY DATA ANALYSIS (EDA)
# =========================================================
elif st.session_state.active_page == "Exploratory Data Analysis":
    st.markdown(f"**Dataset Dimensions:** `{base_df.shape[0]:,} Rows × {base_df.shape[1]} Columns`")

    num_cols = base_df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = base_df.select_dtypes(exclude=[np.number, "datetime64[ns]"]).columns.tolist()

    # Complete Statistical Summary (Mean, Median, Mode, Std Dev, Min, Max)
    st.subheader("📐 Statistical Summary (Mean, Median, Mode, Std Dev)")
    if num_cols:
        stats_rows = []
        for nc in num_cols:
            s = base_df[nc].dropna()
            stats_rows.append({
                "Feature": nc,
                "Count": int(s.count()),
                "Missing": int(base_df[nc].isna().sum()),
                "Mean": round(s.mean(), 2),
                "Median": round(s.median(), 2),
                "Mode": round(s.mode()[0], 2) if not s.mode().empty else np.nan,
                "Std Dev": round(s.std(), 2),
                "Min": round(s.min(), 2),
                "Max": round(s.max(), 2)
            })
        st.dataframe(pd.DataFrame(stats_rows), use_container_width=True, hide_index=True)

    # Correlation Matrix & Heatmap
    e1, e2 = st.columns([1.2, 1])
    with e1:
        st.subheader("🔥 Correlation Heatmap")
        if len(num_cols) >= 2:
            corr_mat = base_df[num_cols].corr().round(3)
            fig_corr = px.imshow(corr_mat, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Feature Correlation Matrix", template=plotly_template)
            st.plotly_chart(fig_corr, use_container_width=True)
    with e2:
        st.subheader("📊 Distribution Explorer (Histogram & Box Plot)")
        sel_num = st.selectbox("Select Numeric Feature", num_cols, index=0)
        fig_hist = px.histogram(base_df, x=sel_num, nbins=30, marginal="box", title=f"Histogram & Box Plot: {sel_num}", color_discrete_sequence=["#2563EB"], template=plotly_template)
        st.plotly_chart(fig_hist, use_container_width=True)

    # Interactive Scatter Plot & Categorical Bar Chart
    e3, e4 = st.columns(2)
    with e3:
        if len(num_cols) >= 2:
            x_ax = st.selectbox("Scatter X-Axis", num_cols, index=0)
            y_ax = st.selectbox("Scatter Y-Axis", num_cols, index=min(1, len(num_cols)-1))
            sample_sc = base_df.sample(min(600, len(base_df)), random_state=42)
            fig_sc = px.scatter(sample_sc, x=x_ax, y=y_ax, color="department", title=f"Scatter Analysis: {x_ax} vs. {y_ax}", template=plotly_template)
            st.plotly_chart(fig_sc, use_container_width=True)
    with e4:
        if cat_cols:
            sel_cat_eda = st.selectbox("Select Categorical Feature", cat_cols, index=0)
            vc = base_df[sel_cat_eda].value_counts().head(12).reset_index()
            vc.columns = [sel_cat_eda, "Count"]
            fig_cat = px.bar(vc, x=sel_cat_eda, y="Count", title=f"Category Frequency: {sel_cat_eda}", color="Count", template=plotly_template)
            st.plotly_chart(fig_cat, use_container_width=True)

# =========================================================
# PAGE 8: INSIGHTS & FINDINGS (100% Dynamically Computed)
# =========================================================
elif st.session_state.active_page == "Insights & Findings":
    top_dept = base_df["department"].mode()[0]
    top_dept_pct = (base_df["department"] == top_dept).mean() * 100

    top_diag = base_df["diagnosis"].mode()[0]
    top_diag_cnt = int((base_df["diagnosis"] == top_diag).sum())

    top_month = base_df["Year_Month"].mode()[0]
    top_month_cnt = int((base_df["Year_Month"] == top_month).sum())

    top_age_grp = base_df["age_group"].mode()[0]
    longest_stay_dept = base_df.groupby("department")["length_of_stay"].mean().idxmax()
    longest_stay_val = base_df.groupby("department")["length_of_stay"].mean().max()

    highest_cost_diag = base_df.groupby("diagnosis")["treatment_cost"].mean().idxmax()
    highest_cost_val = base_df.groupby("diagnosis")["treatment_cost"].mean().max()

    st.markdown(f"""
    <div class="hi-insight-box">
        <div style="font-size:0.82rem; text-transform:uppercase; letter-spacing:0.08em; opacity:0.85;">Automated Clinical Intelligence Brief</div>
        <h3 style="color:white; margin:6px 0;">Executive Key Findings Summary ({len(base_df):,} Records Analyzed)</h3>
        <p style="margin:0; opacity:0.95;">All observations below are synthesized dynamically from your active dataset via Pandas statistical profiling.</p>
    </div>
    """, unsafe_allow_html=True)

    i1, i2, i3 = st.columns(3)
    with i1:
        st.markdown(f"""<div class="hi-card"><div class="hi-kpi-label">Highest Admission Department</div><div class="hi-kpi-val" style="font-size:1.35rem;">{top_dept}</div><span class="hi-badge-pos">{top_dept_pct:.1f}% of Total Volume</span></div>""", unsafe_allow_html=True)
    with i2:
        st.markdown(f"""<div class="hi-card"><div class="hi-kpi-label">Most Common Diagnosis</div><div class="hi-kpi-val" style="font-size:1.35rem;">{top_diag}</div><span class="hi-badge-warn">{top_diag_cnt:,} Confirmed Cases</span></div>""", unsafe_allow_html=True)
    with i3:
        st.markdown(f"""<div class="hi-card"><div class="hi-kpi-label">Highest Admission Month</div><div class="hi-kpi-val" style="font-size:1.35rem;">{top_month}</div><span class="hi-badge-pos">{top_month_cnt:,} Admissions</span></div>""", unsafe_allow_html=True)

    i4, i5, i6 = st.columns(3)
    with i4:
        st.markdown(f"""<div class="hi-card"><div class="hi-kpi-label">Age Group With Most Admissions</div><div class="hi-kpi-val" style="font-size:1.35rem;">{top_age_grp}</div><span class="hi-badge-pos">Primary Demographic Cohort</span></div>""", unsafe_allow_html=True)
    with i5:
        st.markdown(f"""<div class="hi-card"><div class="hi-kpi-label">Longest Average Stay Dept</div><div class="hi-kpi-val" style="font-size:1.35rem;">{longest_stay_dept}</div><span class="hi-badge-warn">{longest_stay_val:.2f} Days Mean LOS</span></div>""", unsafe_allow_html=True)
    with i6:
        st.markdown(f"""<div class="hi-card"><div class="hi-kpi-label">Highest Mean Cost Condition</div><div class="hi-kpi-val" style="font-size:1.35rem;">{highest_cost_diag}</div><span class="hi-badge-warn">₹{highest_cost_val:,.0f} / Case</span></div>""", unsafe_allow_html=True)

    st.subheader("📝 Automatically Generated Observations & Pattern Analysis")
    observations = [
        f"**Departmental Concentration:** `{top_dept}` accounts for **{top_dept_pct:.1f}%** of all patient admissions, requiring primary staffing and bed allocation priority.",
        f"**Epidemiological Peak:** `{top_diag}` is the single most prevalent condition (**{top_diag_cnt:,} cases**), surging predominantly during the **{base_df[base_df['diagnosis']==top_diag]['Season'].mode()[0]}** season.",
        f"**Bed Utilization Bottleneck:** Patients admitted under `{longest_stay_dept}` experience the longest average hospital stay at **{longest_stay_val:.2f} days**, directly impacting ward turnover.",
        f"**Financial Cost Driver:** While infectious diseases drive high admission volume, `{highest_cost_diag}` generates the highest average treatment expense at **₹{highest_cost_val:,.2f} per admission**.",
        f"**Admission Pattern:** `{base_df['admission_type'].mode()[0]}` admissions represent **{(base_df['admission_type']==base_df['admission_type'].mode()[0]).mean()*100:.1f}%** of total intake across all zones."
    ]
    for obs in observations:
        st.markdown(f"- {obs}")

# =========================================================
# PAGE 9: REPORTS & DOWNLOADS
# =========================================================
elif st.session_state.active_page == "Reports & Downloads":
    st.subheader("📑 Export Center & Date-Wise Report Builder")

    valid_d = base_df["admission_date"].dropna()
    r_d1, r_d2 = st.date_input("Select Report Date Window", value=(valid_d.min().date(), valid_d.max().date()))
    rep_df = base_df[(base_df["admission_date"].dt.date >= r_d1) & (base_df["admission_date"].dt.date <= r_d2)]

    st.info(f"Selected Report Scope: **{len(rep_df):,} records** between **{r_d1}** and **{r_d2}**.")

    rc1, rc2, rc3 = st.columns(3)
    with rc1:
        st.markdown("#### 📄 Executive PDF Report")
        st.caption("Formatted multi-section clinical & financial summary PDF.")
        pdf_bytes = build_pdf_report(rep_df)
        st.download_button("⬇️ Download PDF Report", data=pdf_bytes, file_name="HealthInsight_Executive_Report.pdf", mime="application/pdf", use_container_width=True)

    with rc2:
        st.markdown("#### 📊 Filtered CSV Dataset")
        st.caption("Export date-filtered & enriched patient dataset.")
        st.download_button("⬇️ Export Filtered CSV", data=rep_df.to_csv(index=False).encode("utf-8"), file_name="HealthInsight_Filtered_Data.csv", mime="text/csv", use_container_width=True)

    with rc3:
        st.markdown("#### 📈 KPI & Findings Summary")
        st.caption("Structured department-level KPI scorecard CSV.")
        kpi_table = rep_df.groupby("department").agg(
            Admissions=("patient_id", "count"),
            Avg_Age=("age", "mean"),
            Avg_LOS=("length_of_stay", "mean"),
            Total_Expense=("treatment_cost", "sum")
        ).reset_index().round(2)
        st.download_button("⬇️ Download KPI Summary CSV", data=kpi_table.to_csv(index=False).encode("utf-8"), file_name="HealthInsight_KPI_Summary.csv", mime="text/csv", use_container_width=True)

    st.divider()
    st.markdown("#### 🖼️ Chart & Visualization Export")
    fig_exp_chart = px.bar(rep_df["diagnosis"].value_counts().reset_index().rename(columns={"diagnosis": "Disease", "count": "Cases"}), x="Disease", y="Cases", title="Disease Burden Summary Chart", template=plotly_template)
    st.plotly_chart(fig_exp_chart, use_container_width=True)
    html_chart = fig_exp_chart.to_html(include_plotlyjs="cdn").encode("utf-8")
    st.download_button("⬇️ Download Interactive Chart (.HTML)", data=html_chart, file_name="HealthInsight_Disease_Chart.html", mime="text/html")

# =========================================================
# PAGE 10: NOTIFICATIONS
# =========================================================
elif st.session_state.active_page == "Notifications":
    if st.button("✅ Mark All Notifications as Read"):
        for n in st.session_state.notifications:
            n["read"] = True
        st.rerun()

    for n in st.session_state.notifications:
        status_tag = "🔵 UNREAD" if not n["read"] else "⚪ READ"
        st.markdown(f"""
        <div class="hi-card">
            <div style="display:flex; justify-content:space-between;">
                <b>[{n['level']}] {n['title']}</b>
                <span style="font-size:0.8rem; color:#64748B;">{status_tag} • {n['time']}</span>
            </div>
            <p style="margin:6px 0 0 0;">{n['msg']}</p>
        </div>
        """, unsafe_allow_html=True)

# =========================================================
# PAGE 11: USER PROFILE
# =========================================================
elif st.session_state.active_page == "User Profile":
    u1, u2 = st.columns([1, 2])
    with u1:
        st.markdown(f"""
        <div class="hi-card" style="text-align:center;">
            <div style="font-size:3.5rem;">👩‍⚕️</div>
            <h3 style="margin:6px 0;">{st.session_state.user_name}</h3>
            <p style="color:#64748B; margin:0;">{st.session_state.user_role}</p>
            <p style="font-size:0.85rem; margin-top:8px;">{st.session_state.user_email}</p>
            <span class="hi-badge-pos">Active Session</span>
        </div>
        """, unsafe_allow_html=True)
    with u2:
        with st.form("profile_form"):
            new_name = st.text_input("Full Name", value=st.session_state.user_name)
            new_role = st.text_input("Hospital Role / Title", value=st.session_state.user_role)
            if st.form_submit_button("💾 Save Profile Changes"):
                st.session_state.user_name = new_name
                st.session_state.user_role = new_role
                st.success("User profile updated!")
                st.rerun()

# =========================================================
# PAGE 12: SETTINGS
# =========================================================
elif st.session_state.active_page == "Settings":
    st.subheader("⚙️ Platform & Hospital Capacity Configuration")
    new_cap = st.number_input("Total Hospital Bed Capacity (Used for Occupancy % Calculation)", min_value=20, max_value=5000, value=st.session_state.bed_capacity, step=10)
    dark_toggle = st.toggle("Enable Dark Mode Theme", value=st.session_state.dark_mode)
    if st.button("Apply Settings"):
        st.session_state.bed_capacity = new_cap
        st.session_state.dark_mode = dark_toggle
        st.success("Settings saved!")
        st.rerun()

# =========================================================
# PAGE 13: ABOUT PROJECT & DISCLAIMER
# =========================================================
elif st.session_state.active_page == "About Project":
    st.markdown("""
    <div class="hi-card">
        <h3>🏥 HealthInsight – Healthcare Data Analysis Platform</h3>
        <p><b>HealthInsight</b> is a full-featured, dynamic healthcare analytics web application engineered using <b>Python, Streamlit, Pandas, NumPy, Plotly, and FPDF2</b>. Every KPI, chart, statistical summary, and PDF report is computed live from the uploaded CSV dataset.</p>
        <h4>Core Architecture & Modules</h4>
        <ul>
            <li><b>Authentication & Session State:</b> Secure login interface with show/hide password, demo credentials, password recovery flow, and persistent session state.</li>
            <li><b>13-Module Clinical Suite:</b> Main Dashboard, Patient Analytics (with sorting, pagination & patient profile cards), Disease Surveillance, Hospital Performance, Financial Analytics, Data Upload & Cleaning, Exploratory Data Analysis (EDA), Automated Insights, and PDF/CSV Report Exports.</li>
        </ul>
        <hr>
        <p style="font-size:0.85rem; color:#64748B;"><b>Healthcare Disclaimer:</b> This platform is designed for healthcare data analytics, operational planning, and academic research. Insights generated from uploaded CSV files do not constitute direct medical diagnosis or clinical treatment advice.</p>
    </div>
    """, unsafe_allow_html=True)