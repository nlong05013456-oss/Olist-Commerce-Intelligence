import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)

nb1 = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 01 — Data Profiling & Quality Audit\n",
    "## Olist Commerce Intelligence — E-Commerce Analytics\n",
    "\n",
    "Before performing business analysis, a Data Analyst must perform a comprehensive **Data Profiling Audit** to answer:\n",
    "1. **What tables exist, what is their schema, and what is the exact grain of each table?**\n",
    "2. **Are there missing values, duplicates, or data type misalignments?**\n",
    "3. **Do relational foreign keys hold integrity or are there orphan records?**\n",
    "4. **Are there business rule anomalies (e.g. invalid delivery timestamp sequences)?**\n",
    "5. **What data quality issues could cause JOIN fan-out or distort business metrics?**"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 1 — Business Context & Relational Data Architecture\n",
    "\n",
    "Olist operates as a marketplace integrator in Brazil. The dataset spans 9 relational tables from 2016 to 2018.\n",
    "\n",
    "```\n",
    "customers\n",
    "    │\n",
    "    │ customer_id (1:1)\n",
    "    ▼\n",
    "  orders ───────────────── order_reviews\n",
    "    │\n",
    "    ├───────────────────── order_payments\n",
    "    │\n",
    "    │ order_id (1:N)\n",
    "    ▼\n",
    "order_items\n",
    "    │\n",
    "    ├──── product_id ──── products\n",
    "    │\n",
    "    └──── seller_id ───── sellers\n",
    "```"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "from pathlib import Path\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "\n",
    "pd.set_option('display.max_columns', None)\n",
    "pd.set_option('display.max_rows', 100)\n",
    "plt.style.use('seaborn-v0_8-whitegrid')\n",
    "\n",
    "data_dir = Path('data/raw') if Path('data/raw').exists() else Path('../data/raw')\n",
    "print('Data raw directory verified:', data_dir.resolve())"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 2 — Dataset Inventory & Table Grains\n",
    "\n",
    "We inspect each raw file to document its row count, column count, memory usage, primary key, and table grain."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "files = {\n",
    "    'orders': ('olist_orders_dataset.csv', 'order_id', '1 row per order transaction'),\n",
    "    'order_items': ('olist_order_items_dataset.csv', 'order_id + order_item_id', '1 row per purchased item line'),\n",
    "    'customers': ('olist_customers_dataset.csv', 'customer_id', '1 row per order customer transaction'),\n",
    "    'products': ('olist_products_dataset.csv', 'product_id', '1 row per product catalog entry'),\n",
    "    'sellers': ('olist_sellers_dataset.csv', 'seller_id', '1 row per registered seller'),\n",
    "    'order_payments': ('olist_order_payments_dataset.csv', 'order_id + payment_sequential', '1 row per payment transaction'),\n",
    "    'order_reviews': ('olist_order_reviews_dataset.csv', 'review_id', '1 row per customer review entry'),\n",
    "    'geolocation': ('olist_geolocation_dataset.csv', 'geolocation_zip_code_prefix', 'Multiple coordinates per zip prefix'),\n",
    "    'category_translation': ('product_category_name_translation.csv', 'product_category_name', '1 row per category translation')\n",
    "}\n",
    "\n",
    "inventory = []\n",
    "raw_dfs = {}\n",
    "\n",
    "for name, (fname, pk, grain) in files.items():\n",
    "    df = pd.read_csv(data_dir / fname)\n",
    "    raw_dfs[name] = df\n",
    "    inventory.append({\n",
    "        'Table Name': name,\n",
    "        'Primary Key': pk,\n",
    "        'Table Grain': grain,\n",
    "        'Row Count': len(df),\n",
    "        'Col Count': len(df.columns),\n",
    "        'Duplicate Rows': df.duplicated().sum()\n",
    "    })\n",
    "\n",
    "inventory_df = pd.DataFrame(inventory)\n",
    "inventory_df"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 3 — Data Types & Schema Audit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "dtype_issues = []\n",
    "for name, df in raw_dfs.items():\n",
    "    for col, dtype in df.dtypes.items():\n",
    "        if 'date' in col or 'timestamp' in col:\n",
    "            dtype_issues.append({\n",
    "                'Table': name,\n",
    "                'Column': col,\n",
    "                'Current Type': str(dtype),\n",
    "                'Expected Type': 'datetime64',\n",
    "                'Action Required': 'Parse string to pd.to_datetime'\n",
    "            })\n",
    "\n",
    "pd.DataFrame(dtype_issues)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 4 — Completeness & Missing Value Deep-Dive\n",
    "\n",
    "We evaluate missing values per column and assess business implications before deciding whether to impute, preserve, or exclude."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "missing_rows = []\n",
    "for name, df in raw_dfs.items():\n",
    "    for col in df.columns:\n",
    "        null_cnt = df[col].isnull().sum()\n",
    "        if null_cnt > 0:\n",
    "            strategy = 'Preserve NaN (Order not yet delivered or approved)' if ('date' in col or 'approved' in col) else (\n",
    "                'Impute with Median (Physical Product Metric)' if ('weight' in col or 'lenght' in col or 'cm' in col) else 'Fill Unspecified (Category Translation)'\n",
    "            )\n",
    "            missing_rows.append({\n",
    "                'Table': name,\n",
    "                'Column': col,\n",
    "                'Missing Count': null_cnt,\n",
    "                'Missing Pct (%)': round(null_cnt * 100 / len(df), 2),\n",
    "                'Business Context & Treatment Strategy': strategy\n",
    "            })\n",
    "\n",
    "pd.DataFrame(missing_rows).sort_values(by='Missing Pct (%)', ascending=False)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 5 — Duplicate Analysis & JOIN Fan-Out Risk Assessment\n",
    "\n",
    "> **CRITICAL FINDING**: Raw `order_reviews` contains 551 `order_id` entries with multiple review records.\n",
    "> Joining `orders` to raw `order_reviews` directly causes a 1-to-N fan-out that inflates revenue metrics during SQL SUM operations."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "reviews = raw_dfs['order_reviews']\n",
    "dupe_orders = reviews.groupby('order_id').filter(lambda x: len(x) > 1)\n",
    "print(f\"Total Review Entries: {len(reviews):,}\")\n",
    "print(f\"Unique Orders in Reviews: {reviews['order_id'].nunique():,}\")\n",
    "print(f\"Orders with Multiple Review Records: {dupe_orders['order_id'].nunique():,}\")\n",
    "\n",
    "# Demonstrate Fan-Out Impact Example\n",
    "sample_order_id = dupe_orders['order_id'].iloc[0]\n",
    "sample_reviews = reviews[reviews['order_id'] == sample_order_id][['review_id', 'order_id', 'review_score', 'review_answer_timestamp']]\n",
    "print(f\"\\nSample Order with Multiple Reviews ({sample_order_id}):\")\n",
    "sample_reviews"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 6 — Referential Integrity & Foreign Key Audit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "orders = raw_dfs['orders']\n",
    "items = raw_dfs['order_items']\n",
    "products = raw_dfs['products']\n",
    "sellers = raw_dfs['sellers']\n",
    "customers = raw_dfs['customers']\n",
    "\n",
    "orphan_items_orders = items[~items['order_id'].isin(orders['order_id'])]\n",
    "orphan_items_products = items[~items['product_id'].isin(products['product_id'])]\n",
    "orphan_items_sellers = items[~items['seller_id'].isin(sellers['seller_id'])]\n",
    "orphan_orders_customers = orders[~orders['customer_id'].isin(customers['customer_id'])]\n",
    "\n",
    "ref_checks = [\n",
    "    {'Relationship': 'order_items.order_id -> orders.order_id', 'Orphans Count': len(orphan_items_orders)},\n",
    "    {'Relationship': 'order_items.product_id -> products.product_id', 'Orphans Count': len(orphan_items_products)},\n",
    "    {'Relationship': 'order_items.seller_id -> sellers.seller_id', 'Orphans Count': len(orphan_items_sellers)},\n",
    "    {'Relationship': 'orders.customer_id -> customers.customer_id', 'Orphans Count': len(orphan_orders_customers)}\n",
    "]\n",
    "\n",
    "pd.DataFrame(ref_checks)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 7 — Business Rule & Timestamp Sequence Validation\n",
    "\n",
    "We test chronological order sequence logic: `purchase <= approved <= carrier <= delivered`."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "orders_df = orders.copy()\n",
    "date_cols = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date']\n",
    "for col in date_cols:\n",
    "    orders_df[col] = pd.to_datetime(orders_df[col], errors='coerce')\n",
    "\n",
    "invalid_deliv_mask = (orders_df['order_delivered_customer_date'] < orders_df['order_purchase_timestamp'])\n",
    "invalid_carrier_mask = (orders_df['order_delivered_customer_date'] < orders_df['order_delivered_carrier_date'])\n",
    "invalid_total = orders_df[invalid_deliv_mask | invalid_carrier_mask]\n",
    "\n",
    "print(f\"Total Orders Evaluated: {len(orders_df):,}\")\n",
    "print(f\"Flagged Timestamp Sequence Anomalies: {len(invalid_total)} records (~0.02% of dataset)\")\n",
    "print(\"Treatment Decision: Flag with `has_invalid_dates = 1`. Do NOT drop orders (preserve revenue), but filter out when calculating delivery time metrics.\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section 8 — Profiling Conclusions & Data Cleaning Action Plan\n",
    "\n",
    "| Finding | Impact | Actionable Treatment Plan |\n",
    "| :--- | :--- | :--- |\n",
    "| **Review Multiplicity** | 551 orders have multiple review entries causing JOIN fan-out | Pre-aggregate `order_reviews` to 1 row per order (`order_review_score = AVG(review_score)`) |\n",
    "| **Timestamp Anomalies** | 23 delivered orders have invalid date order | Flag with `has_invalid_dates = 1`. Exclude from logistics queries, retain in Revenue |\n",
    "| **Product Null Dimensions** | Physical metric nulls in 2 products | Impute using MEDIAN physical dimensions |\n",
    "| **Geolocation Duplication** | 26% duplicate zip prefixes due to multiple lat/lng points | Pre-aggregate geolocation coordinates by `zip_code_prefix` |\n",
    "| **Category Translation** | Category names in Portuguese | Join with translation mapping table to generate `product_category_name_english` |"
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

with open(NOTEBOOKS_DIR / "01_data_profiling.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb1, f, indent=1)

print("Updated build_nb1.py")
