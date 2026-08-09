import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# 1. NOTEBOOK 01 — DATA PROFILING & QUALITY AUDIT
# ---------------------------------------------------------
nb1 = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 01 — Data Profiling & Quality Audit\n",
    "## Olist Commerce Intelligence — E-Commerce Analytics\n",
    "\n",
    "This notebook conducts a deep-dive data profiling audit across all 9 raw relational tables in the Olist dataset.\n",
    "\n",
    "### Profiling Goals:\n",
    "1. **Schema & Shape Audit**: Inspect row/column dimensions, data types, and memory usage.\n",
    "2. **Completeness & Null Analysis**: Quantify missing values across all columns.\n",
    "3. **Uniqueness & Key Integrity**: Audit Primary Keys (`order_id`, `customer_id`, `product_id`, `seller_id`).\n",
    "4. **Timeline Anomaly Audit**: Detect invalid timestamp sequences (e.g. `delivered < purchase`).\n",
    "5. **Referential Integrity**: Verify Foreign Key linkages between orders, items, reviews, and customers."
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
    "# Set display options\n",
    "pd.set_option('display.max_columns', None)\n",
    "pd.set_option('display.max_rows', 100)\n",
    "plt.style.use('seaborn-v0_8-whitegrid')\n",
    "\n",
    "data_dir = Path('../data/raw')\n",
    "print('Data directory path:', data_dir.resolve())"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 1: Load Raw Datasets & Audit Table Shapes"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "files = {\n",
    "    'customers': 'olist_customers_dataset.csv',\n",
    "    'geolocation': 'olist_geolocation_dataset.csv',\n",
    "    'orders': 'olist_orders_dataset.csv',\n",
    "    'order_items': 'olist_order_items_dataset.csv',\n",
    "    'order_payments': 'olist_order_payments_dataset.csv',\n",
    "    'order_reviews': 'olist_order_reviews_dataset.csv',\n",
    "    'products': 'olist_products_dataset.csv',\n",
    "    'sellers': 'olist_sellers_dataset.csv',\n",
    "    'category_translation': 'product_category_name_translation.csv'\n",
    "}\n",
    "\n",
    "raw_dfs = {}\n",
    "shape_summary = []\n",
    "\n",
    "for name, filename in files.items():\n",
    "    df = pd.read_csv(data_dir / filename)\n",
    "    raw_dfs[name] = df\n",
    "    shape_summary.append({\n",
    "        'Table Name': name,\n",
    "        'File Name': filename,\n",
    "        'Row Count': len(df),\n",
    "        'Column Count': len(df.columns),\n",
    "        'Duplicate Rows': df.duplicated().sum(),\n",
    "        'Missing Cells': df.isnull().sum().sum()\n",
    "    })\n",
    "\n",
    "shape_df = pd.DataFrame(shape_summary)\n",
    "shape_df"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 2: Missing Values & Completeness Audit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "null_summary = []\n",
    "for name, df in raw_dfs.items():\n",
    "    for col in df.columns:\n",
    "        null_cnt = df[col].isnull().sum()\n",
    "        if null_cnt > 0:\n",
    "            null_summary.append({\n",
    "                'Table': name,\n",
    "                'Column': col,\n",
    "                'Missing Count': null_cnt,\n",
    "                'Missing Pct (%)': round((null_cnt / len(df)) * 100, 2)\n",
    "            })\n",
    "\n",
    "null_df = pd.DataFrame(null_summary)\n",
    "null_df.sort_values(by='Missing Pct (%)', ascending=False)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 3: Primary Key Uniqueness Audit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "pk_checks = [\n",
    "    ('orders', 'order_id'),\n",
    "    ('customers', 'customer_id'),\n",
    "    ('products', 'product_id'),\n",
    "    ('sellers', 'seller_id'),\n",
    "    ('order_reviews', 'review_id')\n",
    "]\n",
    "\n",
    "for table_name, pk_col in pk_checks:\n",
    "    df = raw_dfs[table_name]\n",
    "    total = len(df)\n",
    "    unique = df[pk_col].nunique()\n",
    "    is_unique = (total == unique)\n",
    "    print(f\"[{table_name}] PK '{pk_col}': Total={total:,} | Unique={unique:,} | PASS={is_unique}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 4: Timestamp Timeline Sequence Audit (Orders)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "orders = raw_dfs['orders'].copy()\n",
    "date_cols = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date']\n",
    "for col in date_cols:\n",
    "    orders[col] = pd.to_datetime(orders[col], errors='coerce')\n",
    "\n",
    "# Check invalid sequence: Delivered before Purchase\n",
    "invalid_deliv = orders[orders['order_delivered_customer_date'] < orders['order_purchase_timestamp']]\n",
    "print(f\"Orders delivered before purchase timestamp: {len(invalid_deliv)} records\")\n",
    "\n",
    "# Check invalid sequence: Delivered before Carrier handover\n",
    "invalid_carrier = orders[orders['order_delivered_customer_date'] < orders['order_delivered_carrier_date']]\n",
    "print(f\"Orders delivered before carrier handover: {len(invalid_carrier)} records\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 5: Order Review Duplication & Fan-Out Risk Audit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "reviews = raw_dfs['order_reviews']\n",
    "dupe_orders_in_reviews = reviews.groupby('order_id').filter(lambda x: len(x) > 1)\n",
    "print(f\"Total review entries: {len(reviews):,}\")\n",
    "print(f\"Unique order_ids in reviews: {reviews['order_id'].nunique():,}\")\n",
    "print(f\"Orders with multiple review entries: {dupe_orders_in_reviews['order_id'].nunique():,} (Fan-out risk if joined before aggregating)\")"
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

# ---------------------------------------------------------
# 2. NOTEBOOK 02 — DATA CLEANING & FEATURE ENGINEERING
# ---------------------------------------------------------
nb2 = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 02 — Data Cleaning & Feature Engineering\n",
    "## Olist Commerce Intelligence — E-Commerce Analytics\n",
    "\n",
    "This notebook demonstrates step-by-step data cleaning, timestamp anomaly handling, category translation, feature creation, and rule-based RFM scoring."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import sys\n",
    "from pathlib import Path\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "\n",
    "# Add src to path\n",
    "sys.path.append('../src')\n",
    "from data_cleaning import clean_data\n",
    "from feature_engineering import create_features\n",
    "\n",
    "print('Imported cleaning and feature engineering modules successfully.')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 1: Execute Data Cleaning Pipeline"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "cleaned_dfs = clean_data()\n",
    "print('Cleaned tables summary:')\n",
    "for key, df in cleaned_dfs.items():\n",
    "    print(f\" - {key:20s}: {len(df):, } rows x {len(df.columns)} columns\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 2: Verify Review Deduplication (1-to-1 Order Review Score)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "reviews_agg = cleaned_dfs['order_reviews_agg']\n",
    "print(f\"Pre-aggregated Reviews row count: {len(reviews_agg):,}\")\n",
    "print(f\"Unique order_ids in reviews: {reviews_agg['order_id'].nunique():,}\")\n",
    "assert len(reviews_agg) == reviews_agg['order_id'].nunique(), 'Review deduplication failed!'\n",
    "print('SUCCESS: Review table is strictly 1 row per order. JOIN fan-out risk eliminated!')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 3: Execute Feature Engineering Pipeline"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "feature_dfs = create_features(cleaned_dfs)\n",
    "orders_fe = feature_dfs['orders']\n",
    "rfm_fe = feature_dfs['customer_rfm']\n",
    "print('Feature Engineering completed successfully.')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 4: Verify Rule-Based RFM Segmentation Results"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "rfm_summary = rfm_fe.groupby('rfm_segment').agg(\n",
    "    customer_count=('customer_unique_id', 'count'),\n",
    "    avg_recency=('recency', 'mean'),\n",
    "    avg_frequency=('frequency', 'mean'),\n",
    "    total_monetary=('monetary', 'sum')\n",
    ").reset_index()\n",
    "\n",
    "rfm_summary['pct_share'] = round(rfm_summary['customer_count'] * 100 / len(rfm_fe), 2)\n",
    "rfm_summary.sort_values(by='customer_count', ascending=False)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 5: Verify Order Lifecycle & Transaction Sequence"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "seq_summary = orders_fe.groupby('order_customer_type').agg(\n",
    "    order_count=('order_id', 'count'),\n",
    "    total_gross_revenue=('order_revenue', 'sum')\n",
    ").reset_index()\n",
    "seq_summary['order_pct'] = round(seq_summary['order_count'] * 100 / len(orders_fe), 2)\n",
    "seq_summary"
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

with open(NOTEBOOKS_DIR / "02_data_cleaning.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb2, f, indent=1)

print("Notebooks 01_data_profiling.ipynb and 02_data_cleaning.ipynb successfully populated!")
