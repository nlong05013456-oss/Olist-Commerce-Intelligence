"""
Module: feature_engineering.py
Description: Feature Engineering pipeline to create analytical metrics:
Order Revenue, Delivery Days, Delivery Delay, Rule-Based RFM Metrics, Customer Segmentation, and Cohorts.
"""

import pandas as pd
import numpy as np

def create_features(cleaned_dfs):
    print("=== STARTING REFACTORED FEATURE ENGINEERING PIPELINE ===")
    orders = cleaned_dfs["orders"].copy()
    items = cleaned_dfs["order_items"].copy()
    customers = cleaned_dfs["customers"].copy()
    
    # 1. Order-Level Aggregations & Revenue Calculation
    order_item_agg = items.groupby('order_id').agg(
        total_items=('order_item_id', 'count'),
        total_item_price=('price', 'sum'),
        total_freight_value=('freight_value', 'sum')
    ).reset_index()
    
    order_item_agg['order_revenue'] = order_item_agg['total_item_price'] + order_item_agg['total_freight_value']
    
    # Merge order items summary with orders table
    orders = orders.merge(order_item_agg, on='order_id', how='left')
    orders['order_revenue'] = orders['order_revenue'].fillna(0)
    orders['total_item_price'] = orders['total_item_price'].fillna(0)
    orders['total_freight_value'] = orders['total_freight_value'].fillna(0)
    
    # Merge customer_unique_id and customer demographics
    orders = orders.merge(customers[['customer_id', 'customer_unique_id', 'customer_state', 'customer_city']], on='customer_id', how='left')
    
    # Merge pre-aggregated 1-to-1 order review scores (prevents JOIN fan-out)
    if "order_reviews_agg" in cleaned_dfs:
        orders = orders.merge(cleaned_dfs["order_reviews_agg"][['order_id', 'order_review_score']], on='order_id', how='left')
    
    # 2. Logistics & Delivery Milestones
    orders['delivery_days'] = (orders['order_delivered_customer_date'] - orders['order_purchase_timestamp']).dt.total_seconds() / 86400.0
    orders['estimated_delivery_days'] = (orders['order_estimated_delivery_date'] - orders['order_purchase_timestamp']).dt.total_seconds() / 86400.0
    orders['delivery_delay_days'] = (orders['order_delivered_customer_date'] - orders['order_estimated_delivery_date']).dt.total_seconds() / 86400.0
    orders['is_delayed'] = np.where(orders['delivery_delay_days'] > 0, 1, 0)
    
    # Timeline Dimensions
    orders['order_year'] = orders['order_purchase_timestamp'].dt.year
    orders['order_month'] = orders['order_purchase_timestamp'].dt.strftime('%Y-%m')
    
    # 3. Order Sequence & Customer Transaction Lifecycle (Order-Level New vs Returning)
    orders = orders.sort_values(['customer_unique_id', 'order_purchase_timestamp'])
    orders['customer_order_seq'] = orders.groupby('customer_unique_id').cumcount() + 1
    orders['order_customer_type'] = np.where(orders['customer_order_seq'] == 1, 'First Order (New)', 'Subsequent Order (Returning)')
    
    # 4. Customer-Level RFM & Rule-Based Binned Scoring
    valid_orders = orders[orders['order_status'] == 'delivered'].copy()
    snapshot_date = valid_orders['order_purchase_timestamp'].max() + pd.Timedelta(days=1)
    
    rfm = valid_orders.groupby('customer_unique_id').agg(
        first_purchase_date=('order_purchase_timestamp', 'min'),
        last_purchase_date=('order_purchase_timestamp', 'max'),
        frequency=('order_id', 'nunique'),
        monetary=('order_revenue', 'sum')
    ).reset_index()
    
    rfm['first_purchase_month'] = rfm['first_purchase_date'].dt.strftime('%Y-%m')
    rfm['recency'] = (snapshot_date - rfm['last_purchase_date']).dt.days
    rfm['buyer_type'] = np.where(rfm['frequency'] > 1, 'Repeat Buyer', 'Single-Purchase Buyer')
    
    # Recency Quintiles (1 to 5)
    rfm['R_Score'] = pd.qcut(rfm['recency'], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    
    # CRITICAL FIX: Rule-Based Bins for Frequency (Since 97% of buyers have Frequency = 1)
    def assign_f_score(freq):
        if freq == 1:
            return 1
        elif freq == 2:
            return 2
        elif freq == 3:
            return 3
        elif freq in [4, 5]:
            return 4
        else:
            return 5
            
    rfm['F_Score'] = rfm['frequency'].apply(assign_f_score)
    
    # Monetary Quintiles (1 to 5)
    rfm['M_Score'] = pd.qcut(rfm['monetary'], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    # Refined RFM Business Segmentation Rules
    def segment_customer(row):
        r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
        if r >= 4 and f >= 3 and m >= 4:
            return 'Champions'
        elif r >= 3 and f >= 2 and m >= 3:
            return 'Loyal'
        elif r >= 4 and f == 1 and m >= 3:
            return 'Potential Loyalists'
        elif r <= 2 and f >= 2:
            return 'At Risk'
        else:
            return 'Lost'
            
    rfm['rfm_segment'] = rfm.apply(segment_customer, axis=1)
    
    # 5. Cohort Retention Prep
    valid_orders['cohort_month'] = valid_orders.groupby('customer_unique_id')['order_purchase_timestamp'].transform('min').dt.strftime('%Y-%m')
    
    def get_month_offset(df):
        order_period = pd.to_datetime(df['order_month']).dt.to_period('M')
        cohort_period = pd.to_datetime(df['cohort_month']).dt.to_period('M')
        return (order_period.dt.year - cohort_period.dt.year) * 12 + (order_period.dt.month - cohort_period.dt.month)
        
    valid_orders['cohort_index'] = get_month_offset(valid_orders)

    cleaned_dfs["orders"] = orders
    cleaned_dfs["customer_rfm"] = rfm
    cleaned_dfs["valid_orders"] = valid_orders

    print("=== FEATURE ENGINEERING COMPLETE ===")
    return cleaned_dfs
