-- ====================================================================
-- Script: 07_cohort_analysis.sql
-- Description: Customer Monthly Cohort Retention Analysis Matrix.
-- Tracks retention rate percentage month-by-month for each acquisition cohort.
-- Database Target: SQLite (data/processed/olist_clean.db)
-- ====================================================================

-- 1. Step 1: Assign Cohort Month to Each Unique Customer
WITH CustomerCohort AS (
    SELECT 
        customer_unique_id,
        strftime('%Y-%m', MIN(order_purchase_timestamp)) AS cohort_month
    FROM orders
    WHERE order_status = 'delivered'
    GROUP BY customer_unique_id
),

-- Step 2: Track Monthly Activity & Calculate Month Offsets (Cohort Index)
CustomerActivity AS (
    SELECT 
        o.customer_unique_id,
        cc.cohort_month,
        strftime('%Y-%m', o.order_purchase_timestamp) AS order_month,
        (
            (CAST(strftime('%Y', o.order_purchase_timestamp) AS INTEGER) - CAST(strftime('%Y', cc.cohort_month) AS INTEGER)) * 12 +
            (CAST(strftime('%m', o.order_purchase_timestamp) AS INTEGER) - CAST(strftime('%m', cc.cohort_month) AS INTEGER))
        ) AS cohort_index
    FROM orders o
    JOIN CustomerCohort cc ON o.customer_unique_id = cc.customer_unique_id
    WHERE o.order_status = 'delivered'
),

-- Step 3: Count Active Customers by Cohort Month & Month Offset
CohortCounts AS (
    SELECT 
        cohort_month,
        cohort_index,
        COUNT(DISTINCT customer_unique_id) AS active_customers
    FROM CustomerActivity
    GROUP BY cohort_month, cohort_index
),

-- Step 4: Extract Baseline Cohort Size (Month 0)
CohortSizes AS (
    SELECT 
        cohort_month,
        active_customers AS cohort_size
    FROM CohortCounts
    WHERE cohort_index = 0
)

-- Step 5: Build Pivot Retention Matrix (Cohort Month vs Month 0 - 6 Retention %)
SELECT 
    cs.cohort_month,
    cs.cohort_size,
    ROUND(MAX(CASE WHEN cc.cohort_index = 0 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 1) AS month_0_pct,
    ROUND(MAX(CASE WHEN cc.cohort_index = 1 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2) AS month_1_pct,
    ROUND(MAX(CASE WHEN cc.cohort_index = 2 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2) AS month_2_pct,
    ROUND(MAX(CASE WHEN cc.cohort_index = 3 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2) AS month_3_pct,
    ROUND(MAX(CASE WHEN cc.cohort_index = 4 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2) AS month_4_pct,
    ROUND(MAX(CASE WHEN cc.cohort_index = 5 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2) AS month_5_pct,
    ROUND(MAX(CASE WHEN cc.cohort_index = 6 THEN cc.active_customers END) * 100.0 / cs.cohort_size, 2) AS month_6_pct
FROM CohortSizes cs
LEFT JOIN CohortCounts cc ON cs.cohort_month = cc.cohort_month
GROUP BY cs.cohort_month, cs.cohort_size
ORDER BY cs.cohort_month ASC;
