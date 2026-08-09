# Data Dictionary — Olist E-Commerce Dataset

This data dictionary documents table structures, data types, primary/foreign keys, and business definitions for all 9 tables in the dataset.

---

## 1. `olist_orders_dataset`
Core table storing order header information and logistics milestones.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | String (UUID) | PK | Unique identifier of the order | Must be non-null and unique |
| `customer_id` | String (UUID) | FK | Key to customer order transaction (`olist_customers_dataset`) | 1-to-1 relationship per order |
| `order_status` | String | Enum | Status (`delivered`, `shipped`, `canceled`, `invoiced`, etc.) | Only `delivered` is considered for revenue recognition |
| `order_purchase_timestamp` | Timestamp | - | Date and time order was placed | Primary order timeline anchor |
| `order_approved_at` | Timestamp | - | Payment approval timestamp | Must be $\ge$ `order_purchase_timestamp` |
| `order_delivered_carrier_date` | Timestamp | - | Timestamp when order was handed to logistics carrier | Handover milestone |
| `order_delivered_customer_date` | Timestamp | - | Timestamp when order arrived at customer address | Must be $\ge$ `order_delivered_carrier_date` |
| `order_estimated_delivery_date` | Timestamp | - | Estimated delivery date promised to customer | Baseline for calculating delivery delays |

---

## 2. `olist_order_items_dataset`
Line-item detail for each order.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | String (UUID) | FK | Reference to order (`olist_orders_dataset`) | Composite PK (`order_id` + `order_item_id`) |
| `order_item_id` | Integer | PK Component | Sequential number identifying line item in order | Starts at 1 for each order |
| `product_id` | String (UUID) | FK | Reference to product (`olist_products_dataset`) | Product catalog link |
| `seller_id` | String (UUID) | FK | Reference to seller (`olist_sellers_dataset`) | Seller fulfillment link |
| `shipping_limit_date` | Timestamp | - | Seller seller shipping deadline | Fulfillment SLA |
| `price` | Float | Metric | Item selling price (BRL) | Must be $> 0$ |
| `freight_value` | Float | Metric | Freight/Shipping charge (BRL) | Must be $\ge 0$ |

---

## 3. `olist_customers_dataset`
Customer demographic and identifier mapping.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `customer_id` | String (UUID) | PK | Unique key assigned per order transaction | Unique per order |
| `customer_unique_id` | String (UUID) | Business Key | True unique customer identifier | Used to track repeat buyers, RFM & Cohort retention |
| `customer_zip_code_prefix` | String | FK | 5-digit postal code prefix | Linked to geolocation dataset |
| `customer_city` | String | Attribute | Customer city name | Standardized capitalization |
| `customer_state` | String | Attribute | Customer state code (2-letter, e.g., `SP`, `RJ`) | Brazilian state code |

---

## 4. `olist_products_dataset`
Product catalog details.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `product_id` | String (UUID) | PK | Unique product identifier | Primary key |
| `product_category_name` | String | FK | Category name in Portuguese | Translated via `product_category_name_translation` |
| `product_name_lenght` | Float/Int | Attribute | Product name character count | Catalog quality metric |
| `product_description_lenght` | Float/Int | Attribute | Product description character count | Catalog quality metric |
| `product_photos_qty` | Float/Int | Attribute | Number of published product photos | Media quality metric |
| `product_weight_g` | Float | Metric | Product weight in grams | Logistics metric |
| `product_length_cm` | Float | Metric | Product length in centimeters | Packaging metric |
| `product_height_cm` | Float | Metric | Product height in centimeters | Packaging metric |
| `product_width_cm` | Float | Metric | Product width in centimeters | Packaging metric |

---

## 5. `olist_sellers_dataset`
Seller directory details.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `seller_id` | String (UUID) | PK | Unique seller identifier | Primary key |
| `seller_zip_code_prefix` | String | FK | 5-digit postal code prefix | Seller origin location |
| `seller_city` | String | Attribute | Seller city name | City location |
| `seller_state` | String | Attribute | Seller state code (2-letter) | State location |

---

## 6. `olist_order_payments_dataset`
Payment transactions for orders.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | String (UUID) | FK | Reference to order (`olist_orders_dataset`) | An order can have multiple payment methods |
| `payment_sequential` | Integer | Attribute | Payment sequence number | Starts at 1 |
| `payment_type` | String | Enum | Payment method (`credit_card`, `boleto`, `voucher`, `debit_card`) | Payment type classification |
| `payment_installments` | Integer | Attribute | Number of payment installments chosen | Financial flexibility metric |
| `payment_value` | Float | Metric | Transaction amount paid (BRL) | Total payment value per order $\approx$ Total item price + freight |

---

## 7. `olist_order_reviews_dataset`
Customer satisfaction feedback and ratings.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `review_id` | String (UUID) | PK Component | Unique review identifier | Review primary key |
| `order_id` | String (UUID) | FK | Reference to order (`olist_orders_dataset`) | Linked order |
| `review_score` | Integer | Metric | Customer rating score (1 to 5) | Core CSAT metric |
| `review_comment_title` | String | Text | Review header comment | Free text |
| `review_comment_message` | String | Text | Full review message comment | Free text feedback |
| `review_creation_date` | Timestamp | Timeline | Date survey was sent to customer | CSAT timeline |
| `review_answer_timestamp` | Timestamp | Timeline | Date review was submitted by customer | Response timeline |

---

## 8. `olist_geolocation_dataset`
Geographical mapping for zip codes in Brazil.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `geolocation_zip_code_prefix` | String | Business Key | 5-digit zip code prefix | Can have multiple lat/long coordinates per prefix |
| `geolocation_lat` | Float | Coordinate | Latitude coordinate | Maps plotting |
| `geolocation_lng` | Float | Coordinate | Longitude coordinate | Maps plotting |
| `geolocation_city` | String | Attribute | City name | Location name |
| `geolocation_state` | String | Attribute | State code | State location |

---

## 9. `product_category_name_translation`
Language translation mapping table.

| Column | Data Type | Key Type | Description | Business Logic / Validation |
| :--- | :--- | :--- | :--- | :--- |
| `product_category_name` | String | PK | Category name in Portuguese | Join key |
| `product_category_name_english` | String | Attribute | Standard English category translation | Human-readable reporting category |
