# Project Architecture — Olist Commerce Intelligence

This document details the end-to-end **Data Analytics (DA) Workflow** implemented in this project. The goal is to demonstrate a real-world DA process: taking raw relational e-commerce data, auditing quality, preparing business metrics, analyzing via SQL, presenting visually in Power BI, and deriving business recommendations.

---

## 🏗️ Analytics Workflow Flowchart

```
                 OLIST RAW DATA
                       │
                       ▼
              🐍 DATA PROFILING
                       │
                       ▼
               🔍 DATA QUALITY
                       │
                       ▼
                🧹 DATA CLEANING
                       │
                       ▼
             📐 FEATURE ENGINEERING
                       │
                       ▼
                🛢️ SQL ANALYTICS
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

## 🛠️ Tool & Layer Responsibilities

> [!NOTE]
> **Database Role Clarification**:
> SQLite is used strictly as a **lightweight analytical / query serving layer** to run business SQL scripts (`sql/*.sql`), NOT as a complex Data Warehouse engineering project. The focus is 100% on **Business Analytics, Problem Solving & Insights**.

| Tool | Core Responsibility | Key Deliverables |
| :--- | :--- | :--- |
| **Python** | **Data Preparation & Validation**: Audit schema, check nulls/duplicates, clean timestamp anomalies, compute business metrics (Revenue, Delivery Days, Delay, RFM, Cohorts). | `src/data_quality.py`, `src/data_cleaning.py`, `src/feature_engineering.py`, `reports/data_quality_report.html` |
| **SQL** | **Business Analytics Engine**: Query business questions, monthly trends, RFM segmentation, seller performance, cohort retention matrix. | `sql/*.sql` (01 to 07) |
| **Power BI** | **Visualization & Storytelling**: Executive Overview, Customer Analytics, Product & Seller, Operations & Delivery pages. | `dashboard/Olist_Analytics.pbix`, `dashboard/dashboard_guide.md` |
| **Human DA** | **Business Insights & Recommendations**: Finding $\rightarrow$ Why? $\rightarrow$ Business Impact $\rightarrow$ Actionable Recommendation. | `reports/business_insights.md`, `reports/recommendations.md` |
| **ML (V2)** | **Support Layer**: Advanced Churn Prediction / Risk Scoring to support specific business findings from Phase 1. | Deferred to V2 |
