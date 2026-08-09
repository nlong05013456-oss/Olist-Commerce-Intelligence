# Analytical Methodology & Technical Rationale — Defense Guide

This document serves as the technical defense guide for the **Olist Commerce Intelligence** Data Analytics project. It details the explicit business logic, statistical reasoning, and data engineering decisions behind every phase of the pipeline.

---

## 1. Data Quality & JOIN Fan-Out Prevention

### Q: How did you handle duplicate review entries per order to prevent JOIN fan-out?
- **Business Problem**: Raw `order_reviews` contains 551 `order_id` entries with multiple review records (e.g. customer updated review after merchant response). Joining `orders` directly to raw `order_reviews` creates a 1-to-N fan-out that artificially duplicates order rows and inflates `SUM(order_revenue)`.
- **Technical Solution**: In `src/data_cleaning.py`, we pre-aggregate `order_reviews` to a strict grain of **1 row per order** (`order_review_score = AVG(review_score)`).
- **Validation**: `assert len(order_reviews_agg) == order_reviews_agg['order_id'].nunique()`.

---

## 2. Anomaly Treatment — Flagging vs. Dropping Records

### Q: Why flag 23 timestamp sequence anomaly orders (`has_invalid_dates = 1`) instead of dropping them?
- **Business Problem**: 23 delivered orders (~0.02% of total volume) have timestamp sequence errors where `order_delivered_customer_date < order_purchase_timestamp` or `order_delivered_customer_date < order_delivered_carrier_date`.
- **Technical Solution**: We assign `has_invalid_dates = 1` in the base `orders` table. We **do NOT drop** these orders from the dataset because they represent valid completed transactions generating legitimate gross revenue (R$ 15.42M).
- **Application**: 
  - Revenue & Financial Queries: **Include** all orders (`has_invalid_dates` ignored).
  - Delivery Lead Time & Delay Queries: **Filter out** invalid dates (`WHERE has_invalid_dates = 0`).

---

## 3. Missing Value Imputation Strategy

### Q: Why use Median Imputation for missing physical product dimensions instead of filling 0?
- **Business Problem**: Missing physical dimensions (`product_weight_g`, `product_length_cm`, etc.) affect 2 products.
- **Technical Solution**: Filling `0` implies a physical product weighs 0 grams, which distorts statistical summaries. Filling `mean` is sensitive to extreme weight outliers (heavy machinery). We use **`median` imputation** per column to maintain realistic physical distributions.

---

## 4. Rule-Based RFM Segmentation Methodology

### Q: Why use explicit rule-based Frequency bins instead of Quantile Cuts (`pd.qcut`) for RFM scoring?
- **Business Problem**: 97.00% of customers in the Olist dataset are single-time buyers (`frequency = 1` for 90,557 out of 93,358 unique customers). Applying `pd.qcut` on `frequency.rank(method='first')` artificially forces 97% of single-purchase buyers into Frequency scores 1 to 5 purely based on their row position in the DataFrame, incorrectly creating 6,497 fake "Champions".
- **Technical Solution**: We replace quantile cuts with **explicit rule-based Frequency bins**:
  - $F=1$: Frequency == 1 (Single-Purchase Buyer)
  - $F=2$: Frequency == 2
  - $F=3$: Frequency == 3
  - $F=4$: Frequency in [4, 5]
  - $F=5$: Frequency $\ge 6$
- **Result**: Validated Champions count drops to **117 buyers** (0.13%), perfectly consistent with 2,801 total repeat buyers.

---

## 5. Customer Transaction Lifecycle (Monthly New vs. Returning Orders)

### Q: How do you classify monthly New vs Returning customer orders?
- **Business Problem**: Classifying monthly customer transactions using static lifetime customer status distorts monthly acquisition analysis.
- **Technical Solution**: We calculate `customer_order_seq` by sorting orders by purchase timestamp per `customer_unique_id`.
  - Order 1: `First Order (New Customer Transaction)`
  - Order $>1$: `Subsequent Order (Returning Customer Transaction)`

---

## 6. Financial Terminology & Margin Clarification

### Q: Why define Gross Revenue as `price + freight_value` and avoid claiming "profit margins"?
- **Technical Precision**: The Olist dataset contains product selling price (`price`) and freight charge (`freight_value`), but lacks Cost of Goods Sold (COGS), seller acquisition costs, or operational platform overhead. Claiming "profit margins" would be methodologically false. We define:
  - **Merchandise Value**: `SUM(price)`
  - **Freight Value**: `SUM(freight_value)`
  - **Gross Revenue (Order Value Including Freight)**: `SUM(price + freight_value)`

---

## 7. Association vs. Causality Framing

### Q: Why state delivery delay vs customer review score as an "association" rather than "causality"?
- **Analytical Rigor**: Dataset analysis proves that severe delivery delays ($>7$ days) correspond to lower review scores (**1.73★** vs **4.29★** on-time). However, observational data alone establishes statistical **association**, not direct causality. We frame findings as strong correlation and propose dynamic SLA promising strategies.

---

## 8. Role of SQLite & Separation of Concerns

### Q: Why use SQLite as an Analytical Query Serving Layer?
- **Role Positioning**: SQLite serves strictly as a lightweight query layer to execute SQL scripts (`sql/*.sql`) and export clean CSVs for Power BI (`data/processed/powerbi/`). This maintains a clean separation of tools without misrepresenting the project as a Data Engineering warehouse build.

---

## 9. Notebooks vs. Production Script Differentiation

### Q: Why maintain both `notebooks/` and `src/`?
- **`notebooks/` (Exploration & Demonstration)**: Interactive step-by-step evidence, Markdown reasoning, Pandas inspection tables, and EDA visual plots for portfolio reviewers.
- **`src/` (Production & Reproducibility)**: Clean, modular, reproducible Python scripts (`data_cleaning.py`, `feature_engineering.py`, `db_utils.py`) designed to be executed via automated pipelines.
