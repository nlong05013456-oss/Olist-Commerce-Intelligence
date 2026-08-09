import os
import sqlite3
import pandas as pd

db_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "olist_clean.db")
out_path = os.path.join(os.path.dirname(__file__), "..", "reports", "validation_summary.md")

conn = sqlite3.connect(db_path)

out_text = []
out_text.append("# Empirical Metrics Validation Report — Olist Dataset\n")

out_text.append("## 1. Executive Revenue & Order Totals")
df1 = pd.read_sql("""
SELECT 
    COUNT(DISTINCT order_id) AS total_delivered_orders,
    ROUND(SUM(order_revenue), 2) AS gross_revenue_brl,
    ROUND(SUM(total_item_price), 2) AS merchandise_value_brl,
    ROUND(SUM(total_freight_value), 2) AS freight_value_brl,
    ROUND(SUM(order_revenue) / COUNT(DISTINCT order_id), 2) AS aov_brl
FROM orders 
WHERE order_status = 'delivered';
""", conn)
out_text.append("```\n" + df1.to_string(index=False) + "\n```\n")

out_text.append("## 2. Top 5 Customer States by Revenue")
df2 = pd.read_sql("""
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.order_revenue), 2) AS state_revenue_brl,
    ROUND(COUNT(DISTINCT o.order_id) * 100.0 / (SELECT COUNT(DISTINCT order_id) FROM orders WHERE order_status = 'delivered'), 2) AS order_share_pct,
    ROUND(SUM(o.order_revenue) * 100.0 / (SELECT SUM(order_revenue) FROM orders WHERE order_status = 'delivered'), 2) AS revenue_share_pct
FROM orders o 
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state 
ORDER BY state_revenue_brl DESC 
LIMIT 5;
""", conn)
out_text.append("```\n" + df2.to_string(index=False) + "\n```\n")

out_text.append("## 3. Customer Acquisition vs Retention (Repeat Rate)")
df3 = pd.read_sql("""
SELECT 
    customer_type, 
    COUNT(*) AS customer_count, 
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customer_rfm), 2) AS share_pct
FROM customer_rfm 
GROUP BY customer_type;
""", conn)
out_text.append("```\n" + df3.to_string(index=False) + "\n```\n")

out_text.append("## 4. Delivery Delay Buckets vs Average Review Score")
df4 = pd.read_sql("""
SELECT 
    CASE 
        WHEN is_delayed = 0 THEN '01. On-Time / Early'
        WHEN delivery_delay_days <= 3 THEN '02. Delay (1-3 Days)'
        WHEN delivery_delay_days <= 7 THEN '03. Delay (4-7 Days)'
        ELSE '04. Severe Delay (>7 Days)'
    END AS delay_bucket,
    COUNT(DISTINCT o.order_id) AS order_count,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(COUNT(CASE WHEN r.review_score IN (1, 2) THEN 1 END) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS detractor_rate_pct
FROM orders o 
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
GROUP BY delay_bucket 
ORDER BY delay_bucket ASC;
""", conn)
out_text.append("```\n" + df4.to_string(index=False) + "\n```\n")

out_text.append("## 5. RFM Customer Segmentation Breakdown")
df5 = pd.read_sql("""
SELECT 
    rfm_segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customer_rfm), 2) AS share_pct,
    ROUND(SUM(monetary), 2) AS segment_revenue_brl
FROM customer_rfm
GROUP BY rfm_segment
ORDER BY segment_revenue_brl DESC;
""", conn)
out_text.append("```\n" + df5.to_string(index=False) + "\n```\n")

conn.close()

with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n\n".join(out_text))

print("Validation report successfully created!")
