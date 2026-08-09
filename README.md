# Olist Commerce Intelligence — E-Commerce Business & Customer Analytics

![Python](https://img.shields.io/badge/Python-Data_Prep-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-Business_Analytics-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Visualization-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![HTML5](https://img.shields.io/badge/Web_Dashboard-Cyan_Emerald-06B6D4?style=for-the-badge&logo=html5&logoColor=white)
![Role](https://img.shields.io/badge/Role-Data_Analyst-green.svg?style=for-the-badge)

An end-to-end Data Analytics case study evaluating **96,478 delivered orders** (from 99,441 raw orders) and **R$ 15,419,773.75** (R$ 15.42M) in gross order value across Brazilian e-commerce. Designed strictly from a **pure Data Analyst (DA) perspective**:

$$\text{Raw Data} \longrightarrow \text{Data Profiling} \longrightarrow \text{Quality Audit} \longrightarrow \text{Data Cleaning} \longrightarrow \text{Feature Engineering} \longrightarrow \text{SQL Analytics} \longrightarrow \text{Power BI / Web Dashboard} \longrightarrow \text{Insights} \longrightarrow \text{Recommendations}$$

---

## 🌐 Quick Access Links & Web Applications

| Resource / Portal | Description | Direct Access Link |
| :--- | :--- | :--- |
| 🌐 **Interactive Web Dashboard** | Standalone Cyan/Emerald Web Dashboard with interactive Chart.js plots & Deep Insight Synthesis Panels | [**Launch Web Dashboard**](https://raw.githack.com/nlong05013456-oss/Olist-Commerce-Intelligence/main/web_dashboard/index.html) |
| 🏠 **Portfolio Landing Page** | Central GitHub Pages Portfolio Hub with live KPI summary bar and navigation cards | [**Open Portfolio Hub**](https://raw.githack.com/nlong05013456-oss/Olist-Commerce-Intelligence/main/index.html) |
| 📋 **Data Quality Audit Report** | Automated HTML Profiling Report detailing nulls, completeness, duplicate checks, and timestamp anomalies | [**View Quality Audit**](https://raw.githack.com/nlong05013456-oss/Olist-Commerce-Intelligence/main/reports/data_quality_report.html) |
| 🛡️ **Technical Defense Methodology** | 9-Point technical rationale guide explaining review deduplication, rule-based RFM bins, and anomaly flagging | [**Read Defense Guide**](docs/analytical_methodology.md) |
| 📊 **Power BI Desktop Blueprint** | Explicit Power BI Model View topology, anti-fan-out DAX measures, and reconciliation test results | [**View Power BI Guide**](dashboard/dashboard_guide.md) |

---

## 🎯 Project Objectives & Analytical Positioning

- **SQLite as Analytical Query Serving Layer**: Used strictly as a lightweight query layer to execute business SQL analytics scripts (`sql/*.sql`), not misrepresenting the project as a complex Data Warehouse.
- **Python Notebooks for Analytical Evidence**: `notebooks/` showcases step-by-step Data Profiling, Quality Auditing, Cleaning Rationale, Feature Engineering, and Exploratory Visualizations with **embedded output cells & Base64 PNG plots**.
- **Production `src/` Modules**: Modular, reproducible scripts (`data_cleaning.py`, `feature_engineering.py`, `db_utils.py`, `export_powerbi_csvs.py`, `validate_powerbi_grain.py`) for automated pipeline execution.
- **Multi-Grain Power BI & Web Dashboards**: Clean separation between **Power BI Desktop** (`dashboard/`) and **Interactive Web HTML Dashboard** (`web_dashboard/`).
- **5-Step Model Reconciliation**: Verified that Order-Grain Revenue equals Item-Grain Revenue (**R$ 15,419,773.75** with R$ 0.00 discrepancy).

---

## 📐 Canonical Financial & Order Metrics

To ensure strict Data Analytics precision across all reports and dashboards:
- **Total Raw Orders**: **99,441 records** in the raw dataset.
- **Total Delivered Orders (Canonical Population)**: **96,478 delivered orders** used as the primary population for business and revenue analytics.
- **Merchandise Value (Product Price Only)**: `SUM(price)` = **R$ 13,221,498.11** (R$ 13.22M).
- **Freight Value (Shipping Charges Paid)**: `SUM(freight_value)` = **R$ 2,198,275.64** (R$ 2.20M).
- **Gross Revenue (Price + Freight)**: `SUM(price + freight_value)` = **R$ 15,419,773.75** (R$ 15.42M).
- **Average Order Value (AOV)**: **R$ 159.83**.

---

## 📊 Empirical Business Findings (100% Data Verified)

### 1. Market Concentration (São Paulo & Southeast Region)
- **São Paulo (SP)** generates **R$ 5.77 Million** (**37.42%** of total gross revenue) across **40,501 orders** (**41.98%** of total delivered orders).
- Top 3 States (**SP, RJ, MG**) account for **61.5%** of total marketplace turnover.

### 2. Retention Deficit (Repeat Purchase Crisis)
- **97.00%** of customers are single-time buyers (90,557 unique customers).
- Overall **Repeat Purchase Rate is only 3.00%** (2,801 returning buyers). Month-1 cohort retention drops below **0.60%**.

### 3. Delivery Delay Penalty on Customer Review Scores
- On-Time Deliveries maintain an average **Customer Review Score** of **4.29 / 5.00★**.
- Delayed Deliveries drop to **2.57 / 5.00★**.
- Deliveries delayed $>7$ Days collapse to **1.73 / 5.00★**.

---

## 🏗️ Repository Architecture

```
Olist-Commerce-Intelligence/
│
├── README.md                           # Main portfolio README with direct web links
├── index.html                          # 🌐 Central GitHub Pages Portfolio Hub
├── requirements.txt                    # Python environment dependencies
├── LICENSE                             # MIT License
├── .gitignore                          # Git exclusions (ignores raw CSVs & DB cache)
│
├── web_dashboard/                      # 🌐 INTERACTIVE WEB HTML DASHBOARD (Cyan/Emerald)
│   └── index.html                      # Standalone Web Dashboard with Chart.js & Deep Insights
│
├── dashboard/                          # 📊 POWER BI DESKTOP DIRECTORY
│   ├── Olist_Analytics.pbix            # Main Power BI Desktop dashboard file
│   ├── dashboard_guide.md              # Model View topology, DAX library & reconciliation suite
│   └── screenshots/                    # High-res dashboard visual previews
│
├── notebooks/                          # 📚 JUPYTER NOTEBOOKS (With Embedded Outputs)
│   ├── 01_data_profiling.ipynb         # Schema audit, grains, nulls & timestamp anomaly checks
│   ├── 02_data_cleaning.ipynb          # Step-by-step cleaning, median imputation & review dedupe
│   ├── 03_feature_engineering.ipynb   # Revenue, delivery days, rule-based RFM & cohort index
│   └── 04_eda.ipynb                    # Exploratory Visual Analysis with embedded Base64 plots
│
├── src/                                # 🐍 PRODUCTION PYTHON PIPELINE
│   ├── data_quality.py                 # Generates HTML Data Quality Audit report
│   ├── data_cleaning.py                # Cleaning logic & timestamp sequence checks
│   ├── feature_engineering.py          # Computes RFM, Delivery_Days, Delays, Revenue
│   ├── db_utils.py                     # Populates SQLite query serving DB (olist_clean.db)
│   ├── export_powerbi_csvs.py          # Exports 7 clean CSVs for Power BI & Web
│   ├── validate_powerbi_grain.py       # Reconciliation test runner (Diff = R$ 0.00)
│   └── direct_val.py                   # Live empirical data metrics validation script
│
├── sql/                                # 🗄️ SQL BUSINESS ANALYTICS ENGINE
│   ├── 01_revenue_analysis.sql         # Revenue trend, AOV, MoM growth & state split
│   ├── 02_customer_analysis.sql        # New vs Returning, Acquisition, Repeat Rate
│   ├── 03_product_analysis.sql         # Top/Bottom categories, Freight ratios
│   ├── 04_seller_analysis.sql          # Seller revenue, order counts, Review ratings
│   ├── 05_delivery_analysis.sql        # Delivery duration, delay rate vs Review score
│   ├── 06_rfm_analysis.sql             # RFM customer segmentation logic
│   └── 07_cohort_analysis.sql          # Monthly Cohort Retention Matrix
│
├── docs/                               # 🛡️ TECHNICAL METHODOLOGY & BRD
│   ├── business_requirements.md        # BRD document & metric definitions
│   ├── project_architecture.md         # Pipeline workflow & system architecture
│   └── analytical_methodology.md       # Technical Defense Guide (9-Point Rationale)
│
└── reports/                            # 📋 BUSINESS REPORTS & AUDITS
    ├── data_quality_report.html        # Interactive HTML Data Quality Audit
    ├── empirical_validation.txt        # Live verified dataset empirical output
    ├── business_insights.md            # Deep-dive 6-part analytical report
    └── recommendations.md              # Prioritized strategic action roadmap
```

---

## 🚀 How to Run & Reproduce

### 1. Clone & Environment Setup
```bash
git clone https://github.com/nlong05013456-oss/Olist-Commerce-Intelligence.git
cd Olist-Commerce-Intelligence
pip install -r requirements.txt
```

### 2. Run Data Pipeline & Reconciliation Verification
```bash
# Live empirical validation
python src/direct_val.py

# Run Data Cleaning, Feature Engineering & SQLite Creation
python src/db_utils.py

# Run Multi-Grain Reconciliation Test (Diff = R$ 0.00)
python src/validate_powerbi_grain.py

# Export clean CSV files for Power BI / Web
python src/export_powerbi_csvs.py
```

### 3. Verify SQL Analytics
```bash
python src/run_sql_tests.py
```

---

## 📜 License
This project is open-source under the [MIT License](LICENSE).
