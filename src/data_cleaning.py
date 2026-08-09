"""
Module: data_cleaning.py
Description: Refactored Data Cleaning module with strict grain control:
- Pre-aggregates order_reviews to 1 row per order to prevent JOIN fan-out duplication.
- Deduplicates geolocation by zip_code_prefix (mean lat/lng).
- Imputes product dimensions using median (avoiding misleading 0 fills).
- Uses portable relative paths for cross-platform compatibility.
"""

from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

def load_raw_data():
    files = {
        "customers": "olist_customers_dataset.csv",
        "geolocation": "olist_geolocation_dataset.csv",
        "orders": "olist_orders_dataset.csv",
        "order_items": "olist_order_items_dataset.csv",
        "order_payments": "olist_order_payments_dataset.csv",
        "order_reviews": "olist_order_reviews_dataset.csv",
        "products": "olist_products_dataset.csv",
        "sellers": "olist_sellers_dataset.csv",
        "category_translation": "product_category_name_translation.csv"
    }
    dfs = {}
    for key, filename in files.items():
        path = DATA_DIR / filename
        if path.exists():
            dfs[key] = pd.read_csv(path)
        else:
            raise FileNotFoundError(f"Required raw file missing: {filename}")
    return dfs

def clean_data():
    print("=== STARTING REFACTORED DATA CLEANING PIPELINE ===")
    dfs = load_raw_data()
    
    # 1. Clean Orders & Timestamp Logic Audit
    orders = dfs["orders"].copy()
    date_cols = [
        'order_purchase_timestamp', 'order_approved_at', 
        'order_delivered_carrier_date', 'order_delivered_customer_date', 
        'order_estimated_delivery_date'
    ]
    for col in date_cols:
        orders[col] = pd.to_datetime(orders[col], errors='coerce')
    
    orders['order_status'] = orders['order_status'].str.strip().str.lower()
    
    # Flag invalid delivery timestamp sequences (23 records detected)
    invalid_delivery_mask = (orders['order_delivered_customer_date'] < orders['order_purchase_timestamp'])
    invalid_carrier_mask = (orders['order_delivered_customer_date'] < orders['order_delivered_carrier_date'])
    orders['has_invalid_dates'] = (invalid_delivery_mask | invalid_carrier_mask).astype(int)
    print(f"[Orders] Flagged {orders['has_invalid_dates'].sum()} orders with invalid timestamp sequence.")
    
    # 2. Clean Order Items
    items = dfs["order_items"].copy()
    items['shipping_limit_date'] = pd.to_datetime(items['shipping_limit_date'], errors='coerce')
    items = items[(items['price'] > 0) & (items['freight_value'] >= 0)]
    
    # 3. Clean Products — Use Median Imputation for Physical Dimensions
    products = dfs["products"].copy()
    translation = dfs["category_translation"].copy()
    
    products = products.merge(translation, on='product_category_name', how='left')
    products['product_category_name_english'] = products['product_category_name_english'].fillna(
        products['product_category_name'].fillna('unspecified')
    )
    
    # Impute missing physical dimensions using MEDIAN instead of 0
    dim_cols = ['product_name_lenght', 'product_description_lenght', 'product_photos_qty', 
                'product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']
    for col in dim_cols:
        median_val = products[col].median()
        products[col] = products[col].fillna(median_val)

    # 4. Clean Customers & Sellers
    customers = dfs["customers"].copy()
    customers['customer_city'] = customers['customer_city'].str.strip().str.title()
    customers['customer_state'] = customers['customer_state'].str.strip().str.upper()

    sellers = dfs["sellers"].copy()
    sellers['seller_city'] = sellers['seller_city'].str.strip().str.title()
    sellers['seller_state'] = sellers['seller_state'].str.strip().str.upper()

    # 5. Clean Payments
    payments = dfs["order_payments"].copy()
    payments = payments[payments['payment_value'] > 0]
    payments['payment_type'] = payments['payment_type'].str.strip().str.lower()

    # 6. CRITICAL FIX: Deduplicate Order Reviews to 1 Row per Order (Prevents JOIN Fan-Out)
    reviews = dfs["order_reviews"].copy()
    reviews['review_score'] = reviews['review_score'].astype(int)
    reviews['review_creation_date'] = pd.to_datetime(reviews['review_creation_date'], errors='coerce')
    reviews['review_answer_timestamp'] = pd.to_datetime(reviews['review_answer_timestamp'], errors='coerce')
    
    # Pre-aggregate reviews per order_id to prevent fan-out
    order_reviews_agg = reviews.groupby('order_id').agg(
        review_count=('review_id', 'count'),
        order_review_score=('review_score', 'mean'),
        latest_review_date=('review_answer_timestamp', 'max')
    ).reset_index()
    order_reviews_agg['order_review_score'] = order_reviews_agg['order_review_score'].round(2)

    # 7. Deduplicate Geolocation by Zip Code Prefix (Mean Coordinates)
    geo = dfs["geolocation"].copy()
    geo_agg = geo.groupby('geolocation_zip_code_prefix').agg(
        geolocation_lat=('geolocation_lat', 'mean'),
        geolocation_lng=('geolocation_lng', 'mean'),
        geolocation_city=('geolocation_city', 'first'),
        geolocation_state=('geolocation_state', 'first')
    ).reset_index()

    cleaned_dfs = {
        "orders": orders,
        "order_items": items,
        "products": products,
        "customers": customers,
        "sellers": sellers,
        "order_payments": payments,
        "order_reviews_raw": reviews,
        "order_reviews_agg": order_reviews_agg,
        "geolocation": geo_agg
    }
    
    print("=== REFACTORED DATA CLEANING COMPLETE ===")
    return cleaned_dfs

if __name__ == "__main__":
    cleaned = clean_data()
    print("Cleaned tables:", list(cleaned.keys()))
