import os
import pandas as pd
import numpy as np

raw_dir = r"d:\HocTap\Olist-Commerce-Intelligence\data\raw"

orders = pd.read_csv(os.path.join(raw_dir, "olist_orders_dataset.csv"))
items = pd.read_csv(os.path.join(raw_dir, "olist_order_items_dataset.csv"))
customers = pd.read_csv(os.path.join(raw_dir, "olist_customers_dataset.csv"))
reviews = pd.read_csv(os.path.join(raw_dir, "olist_order_reviews_dataset.csv"))

# Delivered orders filter
delivered_orders = orders[orders['order_status'] == 'delivered'].copy()
deliv_count = len(delivered_orders)

# Item values
item_agg = items.groupby('order_id').agg(
    merch=('price', 'sum'),
    freight=('freight_value', 'sum')
).reset_index()
item_agg['rev'] = item_agg['merch'] + item_agg['freight']

deliv_merged = delivered_orders.merge(item_agg, on='order_id', how='left')
total_gross_rev = deliv_merged['rev'].sum()
total_merch = deliv_merged['merch'].sum()
total_freight = deliv_merged['freight'].sum()
aov = total_gross_rev / deliv_count

# SP State Share
cust_merged = deliv_merged.merge(customers[['customer_id', 'customer_state', 'customer_unique_id']], on='customer_id', how='left')
sp_orders = len(cust_merged[cust_merged['customer_state'] == 'SP'])
sp_rev = cust_merged[cust_merged['customer_state'] == 'SP']['rev'].sum()

# Customer types
cust_counts = cust_merged.groupby('customer_unique_id')['order_id'].nunique()
unique_cust = len(cust_counts)
new_cust = (cust_counts == 1).sum()
ret_cust = (cust_counts > 1).sum()

# Review score & delay
cust_merged['deliv_date'] = pd.to_datetime(cust_merged['order_delivered_customer_date'])
cust_merged['est_date'] = pd.to_datetime(cust_merged['order_estimated_delivery_date'])
cust_merged['purch_date'] = pd.to_datetime(cust_merged['order_purchase_timestamp'])

valid_dates = cust_merged[(cust_merged['deliv_date'] >= cust_merged['purch_date']) & (cust_merged['deliv_date'].notnull())].copy()
valid_dates['delay'] = (valid_dates['deliv_date'] - valid_dates['est_date']).dt.total_seconds() / 86400.0
valid_dates['is_delayed'] = np.where(valid_dates['delay'] > 0, 1, 0)

rev_merged = valid_dates.merge(reviews[['order_id', 'review_score']], on='order_id', how='left')

ontime_csat = rev_merged[rev_merged['is_delayed'] == 0]['review_score'].mean()
delayed_csat = rev_merged[rev_merged['is_delayed'] == 1]['review_score'].mean()
late_7_csat = rev_merged[rev_merged['delay'] > 7]['review_score'].mean()

report = f"""
=====================================================
   DIRECT RAW DATASET EMPIRICAL VALIDATION REPORT
=====================================================

1. EXECUTIVE OVERVIEW:
   - Total Delivered Orders: {deliv_count:,}
   - Gross Revenue (Price + Freight): R$ {total_gross_rev:,.2f}
   - Merchandise Value (Price): R$ {total_merch:,.2f}
   - Freight Value (Freight): R$ {total_freight:,.2f}
   - Average Order Value (AOV): R$ {aov:.2f}

2. GEOGRAPHIC DISTRIBUTION (SÃO PAULO):
   - SP Gross Revenue: R$ {sp_rev:,.2f} ({(sp_rev/total_gross_rev)*100:.2f}% of Total Gross Revenue)
   - SP Orders Count: {sp_orders:,} ({(sp_orders/deliv_count)*100:.2f}% of Total Orders)

3. CUSTOMER ACQUISITION VS RETENTION:
   - Total Unique Customers: {unique_cust:,}
   - New Single-Purchase Customers: {new_cust:,} ({(new_cust/unique_cust)*100:.2f}%)
   - Returning Repeat Customers: {ret_cust:,} ({(ret_cust/unique_cust)*100:.2f}%)

4. LOGISTICS DELAY VS REVIEW SCORE (1-5 Stars):
   - On-Time Orders Average Review Score: {ontime_csat:.2f} / 5.00★
   - Delayed Orders Average Review Score: {delayed_csat:.2f} / 5.00★
   - Severe Delay (>7 Days) Review Score: {late_7_csat:.2f} / 5.00★
=====================================================
"""

with open(r"d:\HocTap\Olist-Commerce-Intelligence\reports\empirical_validation.txt", "w", encoding="utf-8") as f:
    f.write(report)

print("EMPIRICAL_VALIDATION_DONE")
