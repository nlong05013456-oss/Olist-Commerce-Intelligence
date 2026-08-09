# Olist Commerce Intelligence — E-Commerce Business & Customer Analytics

![Python](https://img.shields.io/badge/Python-Data_Prep-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-Business_Analytics-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Visualization-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Role](https://img.shields.io/badge/Role-Data_Analyst-green.svg?style=for-the-badge)

An end-to-end Data Analytics project examining **96,478 delivered orders** and **R$ 15.42 Million** in gross order value across Brazil. Designed specifically to demonstrate a complete, practical **Data Analyst Workflow**:

$$\text{Raw Data} \longrightarrow \text{Data Profiling} \longrightarrow \text{Quality Audit} \longrightarrow \text{Data Cleaning} \longrightarrow \text{Feature Engineering} \longrightarrow \text{SQL Analytics} \longrightarrow \text{Power BI} \longrightarrow \text{Insights} \longrightarrow \text{Recommendations}$$

---

## 🎯 Project Objectives & Core Positioning

This project is built from a **pure Data Analyst (DA) perspective**, avoiding unnecessary Data Engineering (DE) or Data Science (DS) bloat:
- **SQLite as Analytical Query Serving Layer**: Used strictly as a lightweight query layer to execute business SQL analytics scripts (`sql/*.sql`), not to claim a complex Data Warehouse.
- **Python Notebooks for Analytical Evidence & Demonstration**: `notebooks/` showcases step-by-step Data Profiling, Quality Auditing, Cleaning Rationale, Feature Engineering, and Exploratory Visualizations.
- **Production `src/` Modules**: Modular, reproducible scripts (`data_cleaning.py`, `feature_engineering.py`, `db_utils.py`) for pipeline re-execution.
- **SQL Analytics Engine**: Runs business queries across 5 core pillars (*Revenue, Customer, Product, Seller, Operations*) plus *RFM Segmentation* & *Cohort Retention Matrix*.
- **Power BI for Visual Storytelling**: 4-page interactive dashboard designed for executive decision-making.
- **Business Insights & Recommendations**: Finding $\rightarrow$ Evidence $\rightarrow$ Interpretation $\rightarrow$ Business Impact $\rightarrow$ Actionable Strategy $\rightarrow$ Limitations.
- **Analytical Defense Guide**: Complete technical defense documentation available at [`docs/analytical_methodology.md`](file:///d:/HocTap/Olist-Commerce-Intelligence/docs/analytical_methodology.md).

---

## 🏗️ Analytics Workflow Flowchart

```
                 OLIST RAW DATA
                       │
                       ▼
             🐍 01 DATA PROFILING
             (Schema & Null Audit)
                       │
                       ▼
             🧹 02 DATA CLEANING
             (Anomaly Flags & Dedupe)
                       │
                       ▼
             📐 03 FEATURE ENGINEER
             (RFM Bins & Sequence)
                       │
                       ▼
             📊 04 EDA ANALYSIS
             (Business Visual Plots)
                       │
                       ▼
             🛢️ SQL BUSINESS ANALYTICS
              /     |      \
             /      |       \
       Revenue   Customer   Operations
          │          │          │
          │        RFM       Delivery
          │      Cohort         │
          └──────────┬──────────┘
                     ▼
               📊 POWER BI
                     │
                     ▼
              🧠 INSIGHTS
                     │
                     ▼
           💡 RECOMMENDATIONS
                     │
                     ▼
          🤖 ML SUPPORT (V2)
```

---

## 📐 Financial Definitions & Terminology

To ensure strict Data Analytics precision:
- **Merchandise Value**: `SUM(price)` = **R$ 13,221,498.11** — Total product selling value.
- **Freight Value**: `SUM(freight_value)` = **R$ 2,198,275.64** — Total shipping charges paid by customers.
- **Gross Revenue (Order Value Including Freight)**: `SUM(price + freight_value)` = **R$ 15,419,773.75** across 96,478 delivered orders.
- **Average Order Value (AOV)**: **R$ 159.83**.
- **Customer Review Score**: Rating score (1 to 5 stars) from `olist_order_reviews_dataset`.

---

## 📊 Empirical Business Findings (100% Data Verified)

### 1. Market Concentration (São Paulo & Southeast Region)
- **São Paulo (SP)** generates **R$ 5.77 Million** (**37.42%** of total gross revenue) across **40,501 orders** (**41.98%** of total delivered orders).
- Top 3 States (**SP, RJ, MG**) account for **61.5%** of total marketplace turnover.

### 2. Retention Deficit (Repeat Rate Crisis)
- **97.00%** of customers are single-time buyers (90,557 unique customers).
- Overall **Repeat Purchase Rate is only 3.00%** (2,801 returning buyers). Month-1 cohort retention drops below **0.60%**.

### 3. Delivery Delay Penalty on Customer Review Scores
- On-Time Deliveries maintain an average **Customer Review Score** of **4.29 / 5.00★**.
- Delayed Deliveries drop to **2.57 / 5.00★**.
- Deliveries delayed $>7$ Days collapse to **1.73 / 5.00★**.

---

## 📁 Repository Structure

```
Olist-Commerce-Intelligence/
│
├── README.md                           # Main repository portfolio presentation
├── requirements.txt                    # Python environment requirements
├── LICENSE                             # MIT License
├── .gitignore                          # Git exclusions (ignores data/raw/*.csv & *.db)
│
├── data/
│   ├── raw/
│   │   └── README.md                   # Instructions to download Kaggle Olist dataset
│   ├── processed/
│   │   ├── README.md                   # SQLite serving layer documentation
│   │   └── powerbi/                    # Clean Power BI-ready CSV files
│   └── data_dictionary/
│       └── data_dictionary.md          # Complete Data Dictionary documentation
│
├── notebooks/                          # Exploration & Demonstration Phase
│   ├── 01_data_profiling.ipynb         # Schema audit, grains, nulls & timestamp anomaly checks
│   ├── 02_data_cleaning.ipynb          # Step-by-step cleaning, median imputation & review dedupe
│   ├── 03_feature_engineering.ipynb   # Revenue, delivery days, rule-based RFM & cohort index
│   └── 04_eda.ipynb                    # Exploratory Visual Analysis across 6 business pillars
│
├── src/                                # Production & Reproducible Pipeline
│   ├── data_quality.py                 # Generates HTML Data Quality Audit report
│   ├── data_cleaning.py                # Cleaning logic & timestamp sequence checks
│   ├── feature_engineering.py          # Computes RFM, Delivery_Days, Delays, Revenue
│   ├── db_utils.py                     # Populates SQLite query serving DB (olist_clean.db)
│   ├── run_sql_tests.py                # Automated SQL query verification runner
│   ├── export_powerbi_csvs.py          # Exports clean CSVs for Power BI Desktop
│   └── direct_val.py                   # Live empirical data metrics validation script
│
├── sql/                                # Business Analytics SQL Engine
│   ├── 01_revenue_analysis.sql         # Revenue trend, AOV, MoM growth & state split
│   ├── 02_customer_analysis.sql        # New vs Returning, Acquisition, Repeat Rate
│   ├── 03_product_analysis.sql         # Top/Bottom categories, Freight ratios
│   ├── 04_seller_analysis.sql          # Seller revenue, order counts, Review ratings
│   ├── 05_delivery_analysis.sql        # Delivery duration, delay rate vs Review score
│   ├── 06_rfm_analysis.sql             # RFM customer segmentation logic
│   └── 07_cohort_analysis.sql          # Monthly Cohort Retention Matrix
│
├── dashboard/
│   ├── Olist_Analytics.pbix            # Power BI Dashboard file
│   ├── dashboard_guide.md              # Layout guide, DAX formulas & theme specs
│   └── screenshots/                    # High-res dashboard visual previews
│
├── reports/
│   ├── data_quality_report.html        # HTML Data Quality Audit Report
│   ├── empirical_validation.txt        # Live verified dataset empirical output
│   ├── business_insights.md            # Deep-dive analytical report
│   └── recommendations.md              # Strategic business action roadmap
│
└── docs/
    ├── business_requirements.md        # BRD document & metric definitions
    ├── project_architecture.md         # Pipeline workflow & system architecture
    └── analytical_methodology.md       # Technical Rationale & Defense Guide
```

---

## 🚀 How to Run & Reproduce

### 1. Clone & Set Up Environment
```bash
git clone https://github.com/your-username/Olist-Commerce-Intelligence.git
cd Olist-Commerce-Intelligence
pip install -r requirements.txt
```

### 2. Run Data Pipeline & Empirical Metrics Verification
```bash
# Execute live empirical dataset validation
python src/direct_val.py

# Run data quality profiling report
python src/data_quality.py

# Execute Data Cleaning, Feature Engineering & SQLite Query DB Creation
python src/db_utils.py

# Export Power BI CSV files
python src/export_powerbi_csvs.py
```

### 3. Verify SQL Analytics
```bash
python src/run_sql_tests.py
```

---

## 📜 License
This project is open-source under the [MIT License](LICENSE).
