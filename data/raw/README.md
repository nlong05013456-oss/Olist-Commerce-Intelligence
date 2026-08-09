# Raw Data Directory

This directory contains the original, un-modified Olist Brazilian E-Commerce Public Dataset downloaded from Kaggle.

## Datasets Included
- `olist_customers_dataset.csv`
- `olist_geolocation_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `product_category_name_translation.csv`

> **Note**: Raw CSV files are excluded from Git version control via `.gitignore`. You can re-download them automatically using `python src/data_quality.py` or directly from Kaggle: `kaggle datasets download -d olistbr/brazilian-ecommerce`.
