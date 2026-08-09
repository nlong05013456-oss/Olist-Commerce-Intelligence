-- ====================================================================
-- Script: 04_seller_analysis.sql
-- Description: Seller Performance Analytics — Revenue Rankings, Order Counts,
-- Average CSAT Review Ratings, and Shipping Delay Rates.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Top 20 Sellers by Gross Revenue Contribution
SELECT 
    s.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(DISTINCT oi.order_id) AS total_orders_fulfilled,
    COUNT(oi.order_item_id) AS total_items_sold,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_seller_revenue_brl,
    ROUND(AVG(r.review_score), 2) AS avg_seller_review_score
FROM sellers s
JOIN order_items oi ON s.seller_id = oi.seller_id
JOIN orders o ON oi.order_id = o.order_id
LEFT JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY s.seller_id, s.seller_city, s.seller_state
ORDER BY total_seller_revenue_brl DESC
LIMIT 20;


-- 2. Seller Operations vs Customer CSAT Rating Matrix
-- Evaluates sellers with high revenue but poor operational ratings
WITH SellerMetrics AS (
    SELECT 
        s.seller_id,
        s.seller_state,
        COUNT(DISTINCT oi.order_id) AS orders_count,
        ROUND(SUM(oi.price + oi.freight_value), 2) AS total_revenue,
        ROUND(AVG(r.review_score), 2) AS avg_review_score,
        ROUND(AVG(o.delivery_days), 1) AS avg_fulfillment_days,
        ROUND(SUM(o.is_delayed) * 100.0 / COUNT(DISTINCT o.order_id), 2) AS seller_delay_rate_pct
    FROM sellers s
    JOIN order_items oi ON s.seller_id = oi.seller_id
    JOIN orders o ON oi.order_id = o.order_id
    LEFT JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY s.seller_id, s.seller_state
    HAVING COUNT(DISTINCT oi.order_id) >= 20
)
SELECT 
    seller_id,
    seller_state,
    orders_count,
    total_revenue,
    avg_review_score,
    avg_fulfillment_days,
    seller_delay_rate_pct,
    CASE 
        WHEN total_revenue >= 20000 AND avg_review_score < 3.8 THEN 'High Revenue - Poor Quality (Risk)'
        WHEN total_revenue >= 20000 AND avg_review_score >= 4.2 THEN 'Star Seller (Top Performer)'
        WHEN avg_review_score < 3.5 THEN 'Critical Operational Issues'
        ELSE 'Standard Seller'
    END AS seller_performance_tier
FROM SellerMetrics
ORDER BY total_revenue DESC;


-- 3. Seller Geographical Concentration
SELECT 
    s.seller_state,
    COUNT(DISTINCT s.seller_id) AS seller_count,
    COUNT(DISTINCT oi.order_id) AS total_orders_fulfilled,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_state_seller_revenue
FROM sellers s
JOIN order_items oi ON s.seller_id = oi.seller_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY s.seller_state
ORDER BY total_state_seller_revenue DESC;
