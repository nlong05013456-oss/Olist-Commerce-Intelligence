-- ====================================================================
-- Script: 01_revenue_analysis.sql
-- Description: Executive Revenue Overview — Total Revenue, AOV, Monthly Growth, 
-- Category Breakdown, and Geographical State Performance.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Executive KPI Summary Card Metrics
SELECT 
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.order_revenue), 2) AS total_revenue_brl,
    ROUND(SUM(o.total_item_price), 2) AS total_product_sales_brl,
    ROUND(SUM(o.total_freight_value), 2) AS total_freight_sales_brl,
    ROUND(SUM(o.order_revenue) / COUNT(DISTINCT o.order_id), 2) AS overall_aov_brl,
    ROUND(AVG(r.review_score), 2) AS avg_customer_review_score
FROM orders o
LEFT JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered';


-- 2. Monthly Revenue Trend & MoM Growth Rate
WITH MonthlyMetrics AS (
    SELECT 
        o.order_month,
        COUNT(DISTINCT o.order_id) AS order_count,
        ROUND(SUM(o.order_revenue), 2) AS monthly_revenue,
        ROUND(AVG(o.order_revenue), 2) AS monthly_aov
    FROM orders o
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_month
)
SELECT 
    order_month,
    order_count,
    monthly_revenue,
    monthly_aov,
    LAG(monthly_revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY order_month)) 
        / LAG(monthly_revenue) OVER (ORDER BY order_month) * 100.0, 2
    ) AS mom_revenue_growth_pct
FROM MonthlyMetrics
ORDER BY order_month ASC;


-- 3. Top 10 Revenue-Generating Product Categories
SELECT 
    p.product_category_name_english AS category_name,
    COUNT(DISTINCT oi.order_id) AS orders_count,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS category_revenue_brl,
    ROUND(AVG(oi.price + oi.freight_value), 2) AS category_aov_brl
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category_name_english
ORDER BY category_revenue_brl DESC
LIMIT 10;


-- 4. Revenue Distribution by Customer State
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.order_revenue), 2) AS state_revenue_brl,
    ROUND(SUM(o.order_revenue) / COUNT(DISTINCT o.order_id), 2) AS state_aov_brl,
    ROUND(
        SUM(o.order_revenue) * 100.0 / (SELECT SUM(order_revenue) FROM orders WHERE order_status = 'delivered'), 2
    ) AS revenue_share_pct
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY state_revenue_brl DESC;
