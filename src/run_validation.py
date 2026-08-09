import sqlite3
import pandas as pd

conn = sqlite3.connect(r"d:\HocTap\Olist-Commerce-Intelligence\data\processed\olist_clean.db")

print("=== 1. EXECUTIVE OVERVIEW ===")
df1 = pd.read_sql("""
SELECT 
    COUNT(DISTINCT order_id) AS delivered_orders,
    ROUND(SUM(order_revenue), 2) AS gross_revenue_brl,
    ROUND(SUM(total_item_price), 2) AS merchandise_val,
    ROUND(SUM(total_freight_value), 2) AS freight_val,
    ROUND(SUM(order_revenue) / COUNT(DISTINCT order_id), 2) AS aov_brl
FROM orders WHERE order_status = 'delivered';
""", conn)
print(df1)

print("\n=== 2. SP STATE SHARE ===")
df2 = pd.read_sql("""
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(o.order_revenue), 2) AS revenue,
    ROUND(SUM(o.order_revenue) * 100.0 / (SELECT SUM(order_revenue) FROM orders WHERE order_status = 'delivered'), 2) AS rev_share_pct
FROM orders o JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state ORDER BY revenue DESC LIMIT 5;
""", conn)
print(df2)

print("\n=== 3. CUSTOMER TYPES ===")
df3 = pd.read_sql("""
SELECT customer_type, COUNT(*) AS count, ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM customer_rfm), 2) AS pct
FROM customer_rfm GROUP BY customer_type;
""", conn)
print(df3)

print("\n=== 4. DELIVERY DELAY VS REVIEW SCORE ===")
df4 = pd.read_sql("""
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
print(df4)

conn.close()
