-- ====================================================================
-- Script: 05_delivery_analysis.sql
-- Description: Logistics & Operations Analytics — Delivery Time Distribution, 
-- On-Time Delivery Rates, State Logistics Bottlenecks, and Delay vs Review Score.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Overall Logistics Performance KPIs
SELECT 
    COUNT(DISTINCT order_id) AS total_delivered_orders,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(AVG(estimated_delivery_days), 1) AS avg_estimated_delivery_days,
    ROUND(SUM(is_delayed) * 100.0 / COUNT(DISTINCT order_id), 2) AS overall_delay_rate_pct,
    ROUND((COUNT(DISTINCT order_id) - SUM(is_delayed)) * 100.0 / COUNT(DISTINCT order_id), 2) AS on_time_delivery_rate_pct
FROM orders
WHERE order_status = 'delivered' AND has_invalid_dates = 0;


-- 2. State-Level Delivery Performance & Logistics Bottlenecks
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(AVG(o.delivery_days), 1) AS avg_actual_delivery_days,
    ROUND(AVG(o.estimated_delivery_days), 1) AS avg_estimated_days,
    ROUND(AVG(o.delivery_days - o.estimated_delivery_days), 1) AS avg_days_variance,
    ROUND(SUM(o.is_delayed) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS state_delay_rate_pct
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
GROUP BY c.customer_state
ORDER BY avg_actual_delivery_days DESC;


-- 3. Crucial Business Insight Matrix: Delivery Delay vs Customer Review Score (CSAT)
-- Proves hypothesis: Customer dissatisfaction increases exponentially with shipping delays.
SELECT 
    r.review_score,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(AVG(o.delivery_days), 1) AS avg_actual_delivery_days,
    ROUND(SUM(o.is_delayed) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS delay_rate_pct,
    ROUND(AVG(CASE WHEN o.is_delayed = 1 THEN o.delivery_delay_days ELSE 0 END), 1) AS avg_delay_days_when_late
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
GROUP BY r.review_score
ORDER BY r.review_score DESC;


-- 4. Shipping Delay Duration Buckets vs Review Score
SELECT 
    CASE 
        WHEN o.is_delayed = 0 THEN '01. On-Time / Early'
        WHEN o.delivery_delay_days <= 3 THEN '02. Minor Delay (1-3 Days)'
        WHEN o.delivery_delay_days <= 7 THEN '03. Moderate Delay (4-7 Days)'
        ELSE '04. Severe Delay (>7 Days)'
    END AS delay_severity_bucket,
    COUNT(DISTINCT o.order_id) AS orders_count,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(COUNT(CASE WHEN r.review_score IN (1, 2) THEN 1 END) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS detractor_rate_pct
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered' AND o.has_invalid_dates = 0
GROUP BY delay_severity_bucket
ORDER BY delay_severity_bucket ASC;
