"""
Module: validate_metrics.py
Description: Empirical validation script to query the actual SQLite database (olist_clean.db)
and extract exact verified numbers for every business metric in the project.
"""

import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "olist_clean.db")

def validate_all_metrics():
    print("==========================================================")
    print("   EMPIRICAL METRICS VALIDATION RUNNER — OLIST DATASET    ")
    print("==========================================================")
    
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database {DB_PATH} not found. Please run python src/db_utils.py first.")
        
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Executive Revenue & Order Totals
    q_exec = """
    SELECT 
        COUNT(DISTINCT order_id) AS total_delivered_orders,
        ROUND(SUM(order_revenue), 2) AS total_gross_revenue_brl,
        ROUND(SUM(total_item_price), 2) AS total_product_sales_brl,
        ROUND(SUM(total_freight_value), 2) AS total_freight_sales_brl,
        ROUND(SUM(order_revenue) / COUNT(DISTINCT order_id), 2) AS overall_aov_brl
    FROM orders
    WHERE order_status = 'delivered';
    """
    exec_df = pd.read_sql(q_exec, conn)
    print("\n--- 1. EXECUTIVE REVENUE OVERVIEW ---")
    print(exec_df.to_string(index=False))
    
    # 2. Geographic Distribution (São Paulo & Southeast)
    q_geo = """
    SELECT 
        c.customer_state,
        COUNT(DISTINCT o.order_id) AS order_count,
        ROUND(SUM(o.order_revenue), 2) AS state_revenue_brl,
        ROUND(COUNT(DISTINCT o.order_id) * 100.0 / (SELECT COUNT(DISTINCT order_id) FROM orders WHERE order_status = 'delivered'), 2) AS order_share_pct,
        ROUND(SUM(o.order_revenue) * 100.0 / (SELECT SUM(order_revenue) FROM orders WHERE order_status = 'delivered'), 2) AS revenue_share_pct
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_state
    ORDER BY state_revenue_brl DESC;
    """
    geo_df = pd.read_sql(q_geo, conn)
    print("\n--- 2. GEOGRAPHIC STATE DISTRIBUTION (TOP 5) ---")
    print(geo_df.head(5).to_string(index=False))
    
    sp_rev = geo_df[geo_df['customer_state'] == 'SP']['state_revenue_brl'].values[0]
    sp_rev_pct = geo_df[geo_df['customer_state'] == 'SP']['revenue_share_pct'].values[0]
    sp_orders = geo_df[geo_df['customer_state'] == 'SP']['order_count'].values[0]
    sp_orders_pct = geo_df[geo_df['customer_state'] == 'SP']['order_share_pct'].values[0]
    top3_rev_pct = geo_df.head(3)['revenue_share_pct'].sum()
    print(f"\n>> EMPIRICAL VALIDATION: SP Revenue = R$ {sp_rev:,.2f} ({sp_rev_pct}%), SP Orders = {sp_orders:,} ({sp_orders_pct}%)")
    print(f">> EMPIRICAL VALIDATION: Top 3 States (SP, RJ, MG) Revenue Share = {top3_rev_pct:.2f}%")

    # 3. Customer Repeat Purchase Rate & New vs Returning
    q_cust = """
    SELECT 
        customer_type,
        COUNT(DISTINCT customer_unique_id) AS unique_customers_count,
        ROUND(COUNT(DISTINCT customer_unique_id) * 100.0 / (SELECT COUNT(DISTINCT customer_unique_id) FROM customer_rfm), 2) AS customer_share_pct,
        SUM(frequency) AS total_orders_placed,
        ROUND(SUM(monetary), 2) AS total_spend_brl
    FROM customer_rfm
    GROUP BY customer_type;
    """
    cust_df = pd.read_sql(q_cust, conn)
    print("\n--- 3. CUSTOMER ACQUISITION VS RETENTION ---")
    print(cust_df.to_string(index=False))
    
    total_cust = cust_df['unique_customers_count'].sum()
    new_cust = cust_df[cust_df['customer_type'] == 'New']['unique_customers_count'].values[0]
    ret_cust = cust_df[cust_df['customer_type'] == 'Returning']['unique_customers_count'].values[0]
    new_pct = (new_cust / total_cust) * 100
    ret_pct = (ret_cust / total_cust) * 100
    print(f"\n>> EMPIRICAL VALIDATION: Total Unique Customers = {total_cust:,}")
    print(f">> EMPIRICAL VALIDATION: New Customers = {new_cust:,} ({new_pct:.2f}%), Returning Customers = {ret_cust:,} ({ret_pct:.2f}%)")

    # 4. RFM Segmentation Breakdown
    q_rfm = """
    SELECT 
        rfm_segment,
        COUNT(DISTINCT customer_unique_id) AS customer_count,
        ROUND(COUNT(DISTINCT customer_unique_id) * 100.0 / (SELECT COUNT(*) FROM customer_rfm), 2) AS customer_share_pct,
        ROUND(SUM(monetary), 2) AS total_segment_revenue_brl,
        ROUND(AVG(recency), 1) AS avg_recency_days,
        ROUND(AVG(frequency), 2) AS avg_frequency
    FROM customer_rfm
    GROUP BY rfm_segment
    ORDER BY customer_count DESC;
    """
    rfm_df = pd.read_sql(q_rfm, conn)
    print("\n--- 4. RFM CUSTOMER SEGMENTATION ---")
    print(rfm_df.to_string(index=False))

    # 5. Delivery Performance & Review Score Correlation
    q_deliv_overall = """
    SELECT 
        COUNT(DISTINCT order_id) AS delivered_orders_evaluated,
        ROUND(AVG(delivery_days), 1) AS avg_actual_delivery_days,
        ROUND(AVG(estimated_delivery_days), 1) AS avg_estimated_delivery_days,
        ROUND(SUM(is_delayed) * 100.0 / COUNT(DISTINCT order_id), 2) AS delay_rate_pct
    FROM orders
    WHERE order_status = 'delivered' AND has_invalid_dates = 0;
    """
    deliv_df = pd.read_sql(q_deliv_overall, conn)
    print("\n--- 5. OVERALL DELIVERY PERFORMANCE ---")
    print(deliv_df.to_string(index=False))

    q_review_delay = """
    SELECT 
        CASE 
            WHEN is_delayed = 0 THEN '01. On-Time / Early'
            WHEN delivery_delay_days <= 3 THEN '02. Delay (1-3 Days)'
            WHEN delivery_delay_days <= 7 THEN '03. Delay (4-7 Days)'
            ELSE '04. Severe Delay (>7 Days)'
        END AS delivery_status_bucket,
        COUNT(DISTINCT o.order_id) AS order_count,
        ROUND(AVG(r.review_score), 2) AS avg_review_score,
        ROUND(COUNT(CASE WHEN r.review_score IN (1, 2) THEN 1 END) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS detractor_rate_pct
    FROM orders o
    JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
    GROUP BY delivery_status_bucket
    ORDER BY delivery_status_bucket ASC;
    """
    review_delay_df = pd.read_sql(q_review_delay, conn)
    print("\n--- 6. DELIVERY DELAY VS CUSTOMER REVIEW SCORE ---")
    print(review_delay_df.to_string(index=False))

    # 7. Cohort Retention Sample (First 5 Cohorts, Month 0 to Month 3)
    q_cohort = """
    WITH CustomerCohort AS (
        SELECT 
            customer_unique_id,
            STRFTTIME('%Y-%m', MIN(order_purchase_timestamp)) AS cohort_month
        FROM orders
        WHERE order_status = 'delivered'
        GROUP BY customer_unique_id
    ),
    CustomerActivity AS (
        SELECT 
            o.customer_unique_id,
            cc.cohort_month,
            (
                (CAST(STRFTTIME('%Y', o.order_purchase_timestamp) AS INTEGER) - CAST(STRFTTIME('%Y', cc.cohort_month) AS INTEGER)) * 12 +
                (CAST(STRFTTIME('%m', o.order_purchase_timestamp) AS INTEGER) - CAST(STRFTTIME('%m', cc.cohort_month) AS INTEGER))
            ) AS cohort_index
        FROM orders o
        JOIN CustomerCohort cc ON o.customer_unique_id = cc.customer_unique_id
        WHERE o.order_status = 'delivered'
    ),
    CohortCounts AS (
        SELECT cohort_month, cohort_index, COUNT(DISTINCT customer_unique_id) AS active_customers
        FROM CustomerActivity GROUP BY cohort_month, cohort_index
    ),
    CohortSizes AS (
        SELECT cohort_month, active_customers AS cohort_size FROM CohortCounts WHERE cohort_index = 0
    )
    SELECT 
        cs.cohort_month,
        cs.cohort_size,
        COALESCE(ROUND(MAX(CASE WHEN cc.cohort_index = 1 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2), 0) AS month_1_retention_pct,
        COALESCE(ROUND(MAX(CASE WHEN cc.cohort_index = 2 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2), 0) AS month_2_retention_pct
    FROM CohortSizes cs
    LEFT JOIN CohortCounts cc ON cs.cohort_month = cc.cohort_month
    GROUP BY cs.cohort_month, cs.cohort_size
    ORDER BY cs.cohort_month ASC
    LIMIT 6;
    """
    cohort_df = pd.read_sql(q_cohort, conn)
    print("\n--- 7. SAMPLE COHORT RETENTION RATES (MONTH 1 & 2) ---")
    print(cohort_df.to_string(index=False))

    conn.close()
    print("\n==========================================================")
    print("   VALIDATION COMPLETED — ALL NUMBERS DERIVED FROM SQL    ")
    print("==========================================================")

if __name__ == "__main__":
    validate_all_metrics()
