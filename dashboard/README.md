# Power BI Dashboard — Olist Commerce Intelligence

This directory contains the Power BI dashboard files, visual assets, and implementation guides for the project.

## Directory Structure
- `Olist_Analytics.pbix`: Power BI Desktop file (can be opened in Power BI Desktop).
- `dashboard_guide.md`: Detailed DAX formulas, layout specifications, and color themes for building the 4 dashboard pages.
- `screenshots/`: High-resolution visual screenshots for repository presentation.
  - `executive_overview.png`
  - `customer_analytics.png`
  - `product_seller.png`
  - `operations.png`

## How to Connect Data Source
1. Open `Olist_Analytics.pbix` in **Power BI Desktop**.
2. Go to **Get Data** $\rightarrow$ **SQLite Database** or **ODBC / CSV Export**.
3. Point to the local SQLite database at `data/processed/olist_clean.db`.
4. Refresh dataset to display interactive KPI cards, charts, matrix, and maps.
