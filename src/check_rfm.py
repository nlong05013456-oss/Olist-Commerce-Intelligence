import sqlite3
import pandas as pd

conn = sqlite3.connect(r"d:\HocTap\Olist-Commerce-Intelligence\data\processed\olist_clean.db")
df = pd.read_sql("""
SELECT 
    rfm_segment,
    COUNT(*) AS count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customer_rfm), 2) AS share_pct,
    ROUND(SUM(monetary), 2) AS segment_revenue
FROM customer_rfm
GROUP BY rfm_segment
ORDER BY count DESC;
""", conn)
print(df)
conn.close()
