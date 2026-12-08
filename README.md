# 🏥 HealthInsight — Clinical & Operational Intelligence Platform

**🔗 Live App:** [https://healthinsight-gbxsikcjyk97b2rqejnjq6.streamlit.app/](https://healthinsight-gbxsikcjyk97b2rqejnjq6.streamlit.app/)

```python
with open("healthinsight_platform/app.py", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if "page =" in line or "st.title" in line or "def " in line or "Health@" in line or "admin@healthinsight.org" in line:
        print(line)


```

```text
Traceback (most recent call last):
  File "<xbox-string>", line 1, in <module>
    with open("healthinsight_platform/app.py", "r", encoding="utf-8") as f:
FileNotFoundError: [Errno 2] No such file or directory: 'healthinsight_platform/app.py'


```

Here is a complete `README.md` ready for your **HealthInsight** repository (`[https://github.com/hemantkumar-0110/HealthInsight](https://github.com/hemantkumar-0110/HealthInsight)`).

```markdown
# ðŸ¥ HealthInsight â€” Clinical & Operational Intelligence Platform

**HealthInsight** is an interactive healthcare data analytics web application built with **Python**, **Streamlit**, **Pandas**, **NumPy**, **Plotly**, and **FPDF2**. All KPIs, charts, statistical summaries, and downloadable reports are computed dynamically from healthcare CSV datasets, with support for custom file uploads, automated data cleaning, light/dark themes, and global record search.

---

## ðŸ“Š Key Modules (13 Integrated Views)

* **Dashboard:** Executive KPI cards (unique patients, admissions, average age, average length of stay, cumulative expenses, readmission risk, and bed occupancy gauge) with date range, department, and gender filters alongside monthly admission/discharge trends, demographic breakdowns, and department cost charts.
* **Patient Analytics:** Searchable, sortable, and paginated patient records table with an individual **Patient Clinical Profile Inspector**.
* **Disease Analysis:** Top diagnoses, case counts and shares, average age/stay/cost by disease, demographic splits, monthly disease trends, and a department-by-diagnosis matrix.
* **Hospital Performance:** Department-wise admission volume, average length of stay, recovery and readmission rates, bed occupancy metrics, efficiency scatter plots, and monthly volume vs. stay charts.
* **Financial Analysis:** Total expenditure, average and median cost per admission, top-spend department highlights, department cost breakdowns, monthly spend trends, and cost distributions by admission type.
* **Data Upload & Cleaning:** Custom CSV upload, upload history tracking, column/missing-value/type audit table, duplicate row removal, median/mode missing-value imputation, reset to raw data, cleaning log, and cleaned CSV download.
* **Exploratory Data Analysis (EDA):** Numeric summary statistics (mean, median, mode, standard deviation, min, max), correlation heatmap, histogram with box plot, scatter explorer, and categorical frequency charts.
* **Insights & Findings:** Dynamically generated observations and highlights from the active dataset.
* **Reports & Downloads:** Date-windowed export for executive **PDF** reports, filtered **CSV** datasets, department KPI summary **CSV** files, and standalone interactive **HTML** charts.
* **Notifications:** Operational and data-quality alerts with read/unread management.
* **User Profile:** Analyst profile card and editable display name/role settings.
* **Settings:** Configurable total hospital bed capacity (used for occupancy calculations) and dark/light theme toggle.
* **About Project:** Architecture summary and usage disclaimer.

---

## ðŸ› ï¸ Tech Stack

* **Web Framework:** Streamlit
* **Data Manipulation & Numerics:** Pandas, NumPy
* **Interactive Visualizations:** Plotly Express, Plotly Graph Objects
* **PDF Report Generation:** FPDF2 (`fpdf`)

---

## âš™ï¸ Local Setup & Run (Windows PowerShell)

1. **Clone the repository and enter the project directory:**
   ```powershell
   git clone [https://github.com/hemantkumar-0110/HealthInsight.git](https://github.com/hemantkumar-0110/HealthInsight.git)
   cd HealthInsight

```

2. **Create and activate a virtual environment:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1

```


3. **Install dependencies:**
```powershell
pip install streamlit pandas numpy plotly fpdf2

```


4. **Launch the app:**
```powershell
streamlit run app.py

```


*(If `app.py` is inside a subfolder such as `healthinsight_platform\app.py`, run `streamlit run healthinsight_platform\app.py`.)*

---

## ðŸ“ Repository Layout

```text
HealthInsight/
â”œâ”€â”€ .gitignore
â”œâ”€â”€ README.md
â””â”€â”€ healthinsight_platform/
    â””â”€â”€ app.py                  # Main Streamlit application


```

## ðŸ“Š Key Modules (13 Integrated Views)
- **Dashboard:** Executive KPIs, filters, and monthly admission/discharge, demographic, disease, and cost charts.
- **Patient Analytics:** Searchable, sortable, paginated patient records and individual **Patient Clinical Profile Inspector**.
- **Disease Analysis:** Disease rankings, demographic breakdowns, monthly trends, and department-by-diagnosis matrix.
- **Hospital Performance:** Department admission volume, average stay, recovery/readmission rates, and bed occupancy.
- **Financial Analysis:** Total, average, and median cost breakdowns across departments, months, and admission types.
- **Data Upload & Cleaning:** CSV upload, column/missing-value audit, duplicate removal, median/mode imputation, cleaning log, and CSV export.
- **Exploratory Data Analysis (EDA):** Numeric summary stats, correlation heatmap, histogram/box plot, scatter plot, and categorical charts.
- **Insights & Findings, Reports & Downloads, Notifications, User Profile, Settings, and About Project.**

## ðŸ› ï¸ Tech Stack
- **Frontend:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Charts:** Plotly Express, Plotly Graph Objects
- **PDF Export:** FPDF2

## ðŸš€ Run Locally
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install streamlit pandas numpy plotly fpdf2
streamlit run app.py

