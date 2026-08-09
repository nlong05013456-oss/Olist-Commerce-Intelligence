-- ====================================================================
-- Script: 03_product_analysis.sql
-- Description: Product & Category Analytics — Top 10 Best Sellers, Bottom 10
-- Performers, Category Freight Impact, and Product Review Scores.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Top 10 Product Categories by Sales Revenue
SELECT 
    p.product_category_name_english AS category_name,
    COUNT(oi.order_item_id) AS total_items_sold,
    ROUND(SUM(oi.price), 2) AS total_product_sales_brl,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_brl,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS gross_revenue_brl,
    ROUND(AVG(oi.price), 2) AS avg_item_price
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category_name_english
ORDER BY gross_revenue_brl DESC
LIMIT 10;


-- 2. Bottom 10 Lowest Revenue Product Categories
SELECT 
    p.product_category_name_english AS category_name,
    COUNT(oi.order_item_id) AS total_items_sold,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS gross_revenue_brl
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category_name_english
ORDER BY gross_revenue_brl ASC
LIMIT 10;


-- 3. Freight Cost Ratio by Product Category (Freight % of Gross Sales)
SELECT 
    p.product_category_name_english AS category_name,
    ROUND(SUM(oi.price), 2) AS total_item_price,
    ROUND(SUM(oi.freight_value), 2) AS total_freight_value,
    ROUND(SUM(oi.freight_value) * 100.0 / SUM(oi.price + oi.freight_value), 2) AS freight_ratio_pct
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category_name_english
HAVING COUNT(oi.order_item_id) > 50
ORDER BY freight_ratio_pct DESC
LIMIT 15;


-- 4. Top 10 Best Selling Individual Products
SELECT 
    oi.product_id,
    p.product_category_name_english AS category_name,
    COUNT(oi.order_item_id) AS total_units_sold,
    ROUND(SUM(oi.price + oi.freight_value), 2) AS total_product_revenue,
    ROUND(AVG(r.review_score), 2) AS avg_product_review_score
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY oi.product_id, p.product_category_name_english
ORDER BY total_product_revenue DESC
LIMIT 10;
