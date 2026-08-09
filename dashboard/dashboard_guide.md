# Power BI Implementation Blueprint, Multi-Grain Data Model & DAX Guide

This guide presents the **Multi-Grain Data Model Topology**, **Analytical Grain-Based DAX Measures**, the **Data Validation Reconciliation Page**, and the **4-Page Visual Layout Architecture** for building the **Olist Commerce Intelligence** Power BI Dashboard.

---

## 🏛️ 1. Multi-Grain Data Model Topology (Model View)

`fact_orders` (Order Grain) and `fact_order_items` (Item Grain) are two distinct fact tables operating at different levels of granularity. 

> ⚠️ **STRICT MODELING RULE**: `dim_products` and `dim_sellers` connect **ONLY to `fact_order_items`** because Product and Seller entities belong strictly to the item grain. NEVER connect `dim_products` or `dim_sellers` directly to `fact_orders`.

```
                      dim_customers
                           │
                           │ 1 : * (customer_id)
                           ▼
                      fact_orders
                           │
                           │ 1 : * (order_id)
                           ▼
                    fact_order_items
                      ▲           ▲
                      │           │
                    * │           │ *
                      │           │
               dim_products    dim_sellers


                      fact_orders
                           │
                           │ 1 : 0..1 (order_id)
                           ▼
                  fact_order_reviews


                   dim_customers
                        │
                        │ 1 : 1 (customer_unique_id)
                        ▼
                   customer_rfm
```

### Cardinality & Relationship Matrix:
| Primary Table (1) | Related Table (*) | Foreign Key | Cardinality | Filter Direction | Grain Scope |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dim_customers` | `fact_orders` | `customer_id` | **1 : *** | Single | Customer $\rightarrow$ Orders |
| `fact_orders` | `fact_order_items` | `order_id` | **1 : *** | Single | Order $\rightarrow$ Order Line Items |
| `dim_products` | `fact_order_items` | `product_id` | **1 : *** | Single | Product Catalog $\rightarrow$ Items |
| `dim_sellers` | `fact_order_items` | `seller_id` | **1 : *** | Single | Seller Registered $\rightarrow$ Items |
| `fact_orders` | `fact_order_reviews` | `order_id` | **1 : 0..1** | Both | Order $\rightarrow$ Reviews (1:1 Aggregated) |
| `dim_customers` | `customer_rfm` | `customer_unique_id` | **1 : 1** | Both | Customer Demographics $\rightarrow$ RFM Score |

---

## 📐 2. Grain-Scoped DAX Measures Library

### Order-Grain DAX Measures (Use for Executive, Trend, State & AOV Visuals)

```dax
// 1. Total Raw Orders
Total Raw Orders = COUNTROWS(fact_orders)

// 2. Total Delivered Orders (Canonical Population)
Total Delivered Orders = 
CALCULATE(
    DISTINCTCOUNT(fact_orders[order_id]),
    fact_orders[order_status] = "delivered"
)

// 3. Gross Revenue (Order Grain)
Gross Revenue Orders = 
CALCULATE(
    SUM(fact_orders[order_revenue]),
    fact_orders[order_status] = "delivered"
)

// 4. Average Order Value (AOV)
AOV = 
DIVIDE([Gross Revenue Orders], [Total Delivered Orders], 0)
```

### Item-Grain DAX Measures (Use for Product, Category & Seller Rankings)

```dax
// 5. Gross Revenue (Item Grain) — For Product Category & Seller Visuals
Gross Revenue Items = 
CALCULATE(
    SUMX(
        fact_order_items,
        fact_order_items[price] + fact_order_items[freight_value]
    ),
    fact_orders[order_status] = "delivered"
)

// 6. Total Merchandise Value (Price Only)
Total Merchandise Value = 
CALCULATE(
    SUM(fact_order_items[price]),
    fact_orders[order_status] = "delivered"
)

// 7. Total Freight Value (Freight Only)
Total Freight Value = 
CALCULATE(
    SUM(fact_order_items[freight_value]),
    fact_orders[order_status] = "delivered"
)
```

### Customer & Operations DAX Measures

```dax
// 8. Average Review Score (Uses 1:1 Pre-Aggregated Review Table)
Average Review Score = 
AVERAGE(fact_order_reviews[order_review_score])

// 9. Repeat Buyer Rate %
Repeat Buyer Rate % = 
VAR TotalBuyers = DISTINCTCOUNT(customer_rfm[customer_unique_id])
VAR RepeatBuyers = CALCULATE(DISTINCTCOUNT(customer_rfm[customer_unique_id]), customer_rfm[buyer_type] = "Repeat Buyer")
RETURN DIVIDE(RepeatBuyers, TotalBuyers, 0) * 100

// 10. Avg Delivery Days
Avg Delivery Days = 
CALCULATE(
    AVERAGE(fact_orders[delivery_days]),
    fact_orders[order_status] = "delivered",
    fact_orders[has_invalid_dates] = 0
)

// 11. Revenue Difference (Reconciliation Measure)
Revenue Difference = 
[Gross Revenue Orders] - [Gross Revenue Items]
```

---

## 🔍 3. Hidden Validation Page Blueprint (Page 0 — Data Reconciliation)

Create a hidden **Data Validation Page** in Power BI to showcase reconciliation proof:

```
              DATA VALIDATION & RECONCILIATION

Metric Indicator            Power BI Measured Value    Reconciliation Status
-----------------------------------------------------------------------------
Raw Orders Count                     99,441                PASS ✅
Delivered Orders Count               96,478                PASS ✅
Order Grain Gross Revenue     R$ 15,419,773.75             PASS ✅
Item Grain Gross Revenue      R$ 15,419,773.75             PASS ✅
Revenue Difference (Diff)            R$ 0.00               PASS ✅ (Zero Discrepancy)
Average Order Value (AOV)           R$ 159.83             PASS ✅
Customer Repeat Rate                 3.00%                 PASS ✅
On-Time Review Score                 4.29★                 PASS ✅
Severe Delay Review Score            1.73★                 PASS ✅
```

---

## 🎨 4. Executive Dashboard Blueprint Architecture

```
                    EXECUTIVE OVERVIEW

 ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐
 │ R$15.42M   │ │ 96,478     │ │ R$159.83   │ │ Repeat 3%  │
 │ Revenue    │ │ Orders     │ │ AOV        │ │ Customers  │
 └────────────┘ └────────────┘ └────────────┘ └────────────┘

 ┌──────────────────────────┐ ┌──────────────────────────┐
 │ Revenue Trend            │ │ Revenue by State         │
 │                          │ │                          │
 │        📈                │ │ SP █████████████         │
 │                          │ │ RJ ███████               │
 └──────────────────────────┘ └──────────────────────────┘

 ┌──────────────────────────┐ ┌──────────────────────────┐
 │ Customer Retention       │ │ Delivery vs Review       │
 │                          │ │                          │
 │ Single 97%               │ │ On-time      ⭐4.29      │
 │ Repeat   3%              │ │ Severe delay ⭐1.73      │
 └──────────────────────────┘ └──────────────────────────┘
```
