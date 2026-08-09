import sqlite3

conn = sqlite3.connect(r"d:\HocTap\Olist-Commerce-Intelligence\data\processed\olist_clean.db")
cur = conn.cursor()

# 1. Total Delivered Orders & Revenue
cur.execute("SELECT COUNT(DISTINCT order_id), SUM(order_revenue), SUM(total_item_price), SUM(total_freight_value) FROM orders WHERE order_status = 'delivered'")
row1 = cur.fetchone()
orders_cnt = row1[0]
gross_rev = row1[1]
merch_val = row1[2]
freight_val = row1[3]

# 2. SP State Share
cur.execute("SELECT COUNT(DISTINCT o.order_id), SUM(o.order_revenue) FROM orders o JOIN customers c ON o.customer_id = c.customer_id WHERE o.order_status = 'delivered' AND c.customer_state = 'SP'")
row2 = cur.fetchone()
sp_orders = row2[0]
sp_rev = row2[1]

# 3. Customer Types
cur.execute("SELECT customer_type, COUNT(*) FROM customer_rfm GROUP BY customer_type")
cust_rows = cur.fetchall()

# 4. Delivery Delay vs Review Score
cur.execute("""
SELECT 
    CASE WHEN is_delayed = 0 THEN 'On-Time' ELSE 'Delayed' END,
    COUNT(DISTINCT o.order_id),
    AVG(r.review_score)
FROM orders o JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
GROUP BY CASE WHEN is_delayed = 0 THEN 'On-Time' ELSE 'Delayed' END
""")
review_rows = cur.fetchall()

conn.close()

output = f"""
=== VERIFIED EMPIRICAL NUMBERS ===
Total Delivered Orders: {orders_cnt:,}
Gross Revenue (Price + Freight): R$ {gross_rev:,.2f}
Merchandise Value (Price): R$ {merch_val:,.2f}
Freight Value (Freight): R$ {freight_val:,.2f}
Average Order Value (AOV): R$ {gross_rev/orders_cnt:,.2f}

São Paulo (SP) Revenue: R$ {sp_rev:,.2f} ({sp_rev*100/gross_rev:.2f}% of Gross Revenue)
São Paulo (SP) Orders: {sp_orders:,} ({sp_orders*100/orders_cnt:.2f}% of Total Orders)

Customer Types:
{cust_rows}

Review Score by Delivery Status:
{review_rows}
"""

with open(r"d:\HocTap\Olist-Commerce-Intelligence\reports\quick_validation.txt", "w", encoding="utf-8") as f:
    f.write(output)

print("QUICK_VAL_COMPLETE")
