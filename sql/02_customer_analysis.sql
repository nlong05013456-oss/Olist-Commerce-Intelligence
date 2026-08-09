-- ====================================================================
-- Script: 02_customer_analysis.sql
-- Description: Customer Analytics — New vs Returning Breakdown, Monthly Customer
-- Acquisition, Order-Level Sequence, and Customer Value.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Overall Customer Buyer Type Summary (Single-Purchase vs Repeat Buyers)
SELECT 
    buyer_type,
    COUNT(DISTINCT customer_unique_id) AS total_customers,
    ROUND(COUNT(DISTINCT customer_unique_id) * 100.0 / (SELECT COUNT(DISTINCT customer_unique_id) FROM customer_rfm), 2) AS customer_share_pct,
    SUM(frequency) AS total_orders_placed,
    ROUND(SUM(monetary), 2) AS total_monetary_brl,
    ROUND(AVG(monetary / frequency), 2) AS avg_buyer_aov
FROM customer_rfm
GROUP BY buyer_type;


-- 2. Monthly Customer Acquisition Trend (First Order Month)
WITH FirstPurchases AS (
    SELECT 
        customer_unique_id,
        MIN(order_purchase_timestamp) AS first_order_time,
        strftime('%Y-%m', MIN(order_purchase_timestamp)) AS acquisition_month
    FROM orders
    WHERE order_status = 'delivered'
    GROUP BY customer_unique_id
)
SELECT 
    acquisition_month,
    COUNT(DISTINCT customer_unique_id) AS new_customers_acquired
FROM FirstPurchases
GROUP BY acquisition_month
ORDER BY acquisition_month ASC;


-- 3. Monthly Order Breakdown by Customer Transaction Type (New vs Returning Order Mix)
SELECT 
    order_month,
    COUNT(DISTINCT CASE WHEN customer_order_seq = 1 THEN order_id END) AS new_customer_first_orders,
    COUNT(DISTINCT CASE WHEN customer_order_seq > 1 THEN order_id END) AS returning_customer_repeat_orders,
    COUNT(DISTINCT order_id) AS total_monthly_orders,
    ROUND(
        COUNT(DISTINCT CASE WHEN customer_order_seq > 1 THEN order_id END) * 100.0 / COUNT(DISTINCT order_id), 2
    ) AS repeat_order_share_pct
FROM orders
WHERE order_status = 'delivered'
GROUP BY order_month
ORDER BY order_month ASC;


-- 4. Customer Distribution & Revenue by State
SELECT 
    c.customer_state,
    COUNT(DISTINCT c.customer_unique_id) AS total_unique_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.order_revenue), 2) AS state_monetary_brl,
    ROUND(SUM(o.order_revenue) / COUNT(DISTINCT c.customer_unique_id), 2) AS revenue_per_unique_customer
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_unique_customers DESC;
