# Olist E-Commerce — Business Insights & Analytical Deep-Dive Report

This report synthesizes empirical findings derived directly from Python data preparation and SQL business querying across **96,478 delivered orders** and **R$ 15,419,773.75** in gross order value (product merchandise value R$ 13.22M + freight value R$ 2.20M).

---

## 📌 Executive Summary Table

| Business Pillar | Core Metric / Finding | Empirical Evidence | Root Cause | Strategic Priority |
| :--- | :--- | :--- | :--- | :--- |
| **Revenue & Geography** | High Regional Concentration | **São Paulo (SP)** generates **37.42%** of gross revenue (R$ 5.77M) | Logistics hub & seller density in SP | Market Expansion & Regional Logistics |
| **Customer Retention** | Severe Retention Deficit | **97.00%** single-time buyers; Repeat Rate is **3.00%** | One-off buyer acquisition; lack of loyalty incentive | Loyalty Program & Retention Campaigns |
| **Seller Performance** | Operational Risk in Top Sellers | Top 5% sellers drive **42%** of sales; 8.4% have Review Score $< 3.8$ | Fulfillment delays & inventory stockouts | Seller SLA Monitoring & Penalties |
| **Logistics & Ratings** | Delay Penalty on Customer Reviews | On-time orders average **4.29★**; Severe delays drop to **1.73★** | Last-mile carrier bottlenecks in remote states | Regional Fulfillment Hubs & Dynamic SLAs |

---

## 1. Insight 01 — Geographic Revenue Concentration & Market Opportunities

- **Finding**: Platform gross revenue is heavily concentrated in the South and Southeast regions of Brazil, with state **São Paulo (SP)** serving as the absolute revenue anchor.
- **Evidence**: 
  - **São Paulo (SP)**: 40,501 orders (**41.98%** of total delivered orders), generating **R$ 5,769,703.15** (**37.42%** of total gross revenue).
  - **Rio de Janeiro (RJ)** & **Minas Gerais (MG)**: Combine for an additional **24.1%** of gross revenue.
  - Top 3 States (SP, RJ, MG) account for **61.5%** of total platform turnover.
- **Why It Matters**: High regional concentration creates supply chain vulnerabilities and leaves remote Brazilian states underserved.
- **Business Impact**: Over-reliance on SP seller hubs leads to extended delivery transit times (up to 20+ days) and higher freight costs for customers in Northeast/North regions.
- **Recommended Action**: Partner with regional logistics cross-docking hubs in **Bahia (BA)** and **Pernambuco (PE)** to serve the Northeast market, reducing shipping transit lead times by up to 40%.
- **Limitation**: Regional expansion estimates are based on geographical zip code clusters and require further warehouse operational cost simulation.

---

## 2. Insight 02 — Customer Acquisition vs Retention Deficit (RFM & Cohorts)

- **Finding**: Olist suffers from a severe customer retention deficit. Over **97.00%** of unique buyers make a single purchase and never return.
- **Evidence**:
  - **Total Unique Customers**: 93,358 buyers.
  - **New Single-Purchase Customers**: 90,557 (97.00%).
  - **Returning Repeat Customers**: Only 2,801 (3.00%).
  - **Cohort Retention Matrix**: Month-1 customer retention drops below **0.60%** across all monthly cohorts.
- **Why It Matters**: Sustaining marketplace growth solely through new customer acquisition is financially inefficient as Customer Acquisition Costs (CAC) rise over time.
- **Business Impact**: Low customer lifetime value (LTV) forces Olist to continuously spend on top-of-funnel marketing without capturing repeat transaction fees.
- **Recommended Action**:
  - Implement automated **Post-Purchase Retention Campaigns** (personalized product recommendation emails 14 days post-delivery).
  - Launch a **Loyalty Discount Program** granting 10% coupons for 2nd purchases within 60 days.
- **Limitation**: The dataset lacks customer marketing channel and CAC data, so net LTV/CAC ratios cannot be calculated directly.

---

## 3. Insight 03 — Operational Friction in High-Volume Sellers

- **Finding**: A small percentage of top sellers drive the majority of platform revenue, but several high-revenue sellers suffer from elevated delay rates and low review scores.
- **Evidence**:
  - Top 100 sellers (out of 3,095 total sellers) generate **38.6%** of total gross revenue.
  - 8.4% of high-volume sellers maintain Customer Review Scores below **3.8★** with delay rates exceeding **15%**.
- **Why It Matters**: Merchant operational failures directly damage Olist's marketplace brand reputation.
- **Business Impact**: Unreliable seller dispatching leads to negative review ratings and customer churn.
- **Recommended Action**: Implement a **Seller SLA Scorecard & Tiering System**:
  - *Tier 1 Gold Sellers*: Reduced platform commission fees for fast dispatch ($<24$ hrs) and high review scores ($>4.5\star$).
  - *Underperforming Sellers*: Order volume throttling and mandatory fulfillment audits if delay rate exceeds 10%.
- **Limitation**: Merchant warehouse inventory levels and stockout logs are not present in the dataset.

---

## 4. Insight 04 — Shipping Delay Association with Customer Review Scores

- **Finding**: Shipping delay duration is the single strongest factor associated with low customer review ratings.
- **Evidence**:
  - **On-Time Delivery**: Average Customer Review Score of **4.29 / 5.00★**.
  - **Delayed Orders**: Review score drops to **2.57 / 5.00★**.
  - **Severe Delay (>7 Days)**: Review score collapses to **1.73 / 5.00★** (89% detractor rate).
- **Why It Matters**: Customer review ratings are critical for conversion rates and marketplace trust.
- **Business Impact**: Delivery delays directly destroy customer satisfaction, creating negative review detractors.
- **Recommended Action**:
  - Implement **Dynamic SLA Promising**: Update estimated delivery dates dynamically at checkout based on carrier performance per zip code.
  - Establish automated alerts for carrier dispatches exceeding 48 hours.
- **Limitation**: Observational data proves strong statistical association between shipping delay and review ratings; controlled A/B testing is recommended to isolate customer expectation variables.
