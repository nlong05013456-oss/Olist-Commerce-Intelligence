-- ====================================================================
-- Script: 06_rfm_analysis.sql
-- Description: Customer RFM Segmentation Analysis — Breakdown of Customer Base
-- by Champions, Loyal, Potential Loyalists, At Risk, and Lost segments.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Executive RFM Segment Distribution Overview
SELECT 
    rfm_segment,
    COUNT(DISTINCT customer_unique_id) AS customer_count,
    ROUND(COUNT(DISTINCT customer_unique_id) * 100.0 / (SELECT COUNT(*) FROM customer_rfm), 2) AS customer_share_pct,
    ROUND(SUM(monetary), 2) AS total_segment_revenue_brl,
    ROUND(SUM(monetary) * 100.0 / (SELECT SUM(monetary) FROM customer_rfm), 2) AS revenue_share_pct,
    ROUND(AVG(recency), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_purchase_frequency,
    ROUND(AVG(monetary), 2) AS avg_monetary_spend_brl
FROM customer_rfm
GROUP BY rfm_segment
ORDER BY total_segment_revenue_brl DESC;


-- 2. Customer Value Tiering & Distribution Bins
SELECT 
    CASE 
        WHEN monetary >= 1000 THEN 'Tier 1: VIP (>R$ 1,000)'
        WHEN monetary >= 500 THEN 'Tier 2: High Value (R$ 500 - 1,000)'
        WHEN monetary >= 200 THEN 'Tier 3: Medium Value (R$ 200 - 500)'
        ELSE 'Tier 4: Low Value (<R$ 200)'
    END AS customer_value_tier,
    COUNT(DISTINCT customer_unique_id) AS customer_count,
    ROUND(SUM(monetary), 2) AS tier_revenue_brl,
    ROUND(AVG(frequency), 2) AS avg_orders_per_customer
FROM customer_rfm
GROUP BY customer_value_tier
ORDER BY tier_revenue_brl DESC;


-- 3. Top 20 Most Valuable Individual Customers
SELECT 
    r.customer_unique_id,
    c.customer_state,
    r.frequency AS lifetime_orders,
    ROUND(r.monetary, 2) AS lifetime_spend_brl,
    r.recency AS days_since_last_order,
    r.rfm_segment
FROM customer_rfm r
LEFT JOIN customers c ON r.customer_unique_id = c.customer_unique_id
GROUP BY r.customer_unique_id
ORDER BY lifetime_spend_brl DESC
LIMIT 20;
