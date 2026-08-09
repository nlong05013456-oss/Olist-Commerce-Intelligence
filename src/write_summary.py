import sqlite3
import pandas as pd

conn = sqlite3.connect(r"d:\HocTap\Olist-Commerce-Intelligence\data\processed\olist_clean.db")

df_exec = pd.read_sql("""
SELECT 
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(order_revenue), 2) AS gross_revenue_brl,
    ROUND(SUM(total_item_price), 2) AS merchandise_val,
    ROUND(SUM(total_freight_value), 2) AS freight_val,
    ROUND(SUM(order_revenue) / COUNT(DISTINCT order_id), 2) AS aov_brl
FROM orders WHERE order_status = 'delivered';
""", conn)

df_geo = pd.read_sql("""
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(o.order_revenue), 2) AS state_revenue_brl,
    ROUND(SUM(o.order_revenue) * 100.0 / (SELECT SUM(order_revenue) FROM orders WHERE order_status = 'delivered'), 2) AS rev_share_pct
FROM orders o JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state ORDER BY state_revenue_brl DESC LIMIT 5;
""", conn)

df_cust = pd.read_sql("""
SELECT customer_type, COUNT(*) AS count, ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM customer_rfm), 2) AS pct
FROM customer_rfm GROUP BY customer_type;
""", conn)

df_delay = pd.read_sql("""
SELECT 
    CASE 
        WHEN is_delayed = 0 THEN '01. On-Time / Early'
        WHEN delivery_delay_days <= 3 THEN '02. Delay (1-3 Days)'
        WHEN delivery_delay_days <= 7 THEN '03. Delay (4-7 Days)'
        ELSE '04. Severe Delay (>7 Days)'
    END AS delay_bucket,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(COUNT(CASE WHEN r.review_score IN (1, 2) THEN 1 END) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS detractor_rate_pct
FROM orders o JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
GROUP BY delay_bucket ORDER BY delay_bucket ASC;
""", conn)

conn.close()

md_content = f"""# Empirical Validation Report — Olist Dataset

All figures below are extracted directly from `data/processed/olist_clean.db` via SQL queries.

## 1. Executive Revenue & Order Totals
- **Total Delivered Orders**: {df_exec['total_orders'].values[0]:,}
- **Gross Revenue (Price + Freight)**: R$ {df_exec['gross_revenue_brl'].values[0]:,.2f}
- **Merchandise Value (Price)**: R$ {df_exec['merchandise_val'].values[0]:,.2f}
- **Freight Value (Freight)**: R$ {df_exec['freight_val'].values[0]:,.2f}
- **Average Order Value (AOV)**: R$ {df_exec['aov_brl'].values[0]:,.2f}

## 2. Top 5 Customer States by Gross Revenue
{df_geo.to_string(index=False)}

## 3. Customer Acquisition vs Retention (Repeat Rate)
{df_cust.to_string(index=False)}

## 4. Shipping Delay vs Customer Review Score
{df_delay.to_string(index=False)}
"""

with open(r"d:\HocTap\Olist-Commerce-Intelligence\reports\validation_summary.md", "w", encoding="utf-8") as f:
    f.write(md_content)

print("SUCCESSFULLY_WRITTEN_VALIDATION_MD")
