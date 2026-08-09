import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)

nb3 = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 03 — Feature Engineering & Business Metrics\n",
    "## Olist Commerce Intelligence — E-Commerce Analytics\n",
    "\n",
    "This notebook transforms cleaned raw tables into analytical business metrics:\n",
    "1. **Gross Revenue & Merchandise Value**: `price + freight_value` per order.\n",
    "2. **Logistics Metrics**: `delivery_days`, `delivery_delay_days`, `is_delayed` flags.\n",
    "3. **Customer Transaction Lifecycle**: Order sequence numbering (`customer_order_seq`).\n",
    "4. **Rule-Based Binned RFM Segmentation**: Methodologically binned Recency, Frequency, and Monetary scores.\n",
    "5. **Cohort Retention Indexes**: Acquisition cohort month and month offsets."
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
    "sys.path.append('../src')\n",
    "from data_cleaning import clean_data\n",
    "from feature_engineering import create_features\n",
    "\n",
    "print('Loaded feature engineering modules successfully.')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 1: Execute Cleaning & Feature Engineering Pipeline"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "cleaned_dfs = clean_data()\n",
    "feature_dfs = create_features(cleaned_dfs)\n",
    "\n",
    "orders = feature_dfs['orders']\n",
    "rfm = feature_dfs['customer_rfm']\n",
    "print(f\"Feature engineered orders table: {len(orders):,} rows x {len(orders.columns)} columns\")\n",
    "print(f\"Feature engineered RFM table: {len(rfm):,} rows x {len(rfm.columns)} columns\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 2: Financial Metrics Breakdown & Verification"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "delivered = orders[orders['order_status'] == 'delivered']\n",
    "\n",
    "total_gross_revenue = delivered['order_revenue'].sum()\n",
    "total_merchandise_val = delivered['total_item_price'].sum()\n",
    "total_freight_val = delivered['total_freight_value'].sum()\n",
    "aov = total_gross_revenue / len(delivered)\n",
    "\n",
    "print(f\"Total Delivered Orders: {len(delivered):,}\")\n",
    "print(f\"Gross Revenue (Price + Freight): R$ {total_gross_revenue:,.2f}\")\n",
    "print(f\"Merchandise Value (Price): R$ {total_merchandise_val:,.2f}\")\n",
    "print(f\"Freight Value (Freight): R$ {total_freight_val:,.2f}\")\n",
    "print(f\"Average Order Value (AOV): R$ {aov:.2f}\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 3: Order Sequence & Customer Transaction Lifecycle\n",
    "\n",
    "> **DATA ANALYST METHODOLOGY**: Rather than using lifetime frequency to classify monthly customer transactions, we assign `customer_order_seq` per customer over time. Order 1 is classified as 'First Order (New)', and orders >1 are classified as 'Subsequent Order (Returning)'."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "seq_summary = delivered.groupby('order_customer_type').agg(\n",
    "    order_count=('order_id', 'count'),\n",
    "    total_gross_revenue=('order_revenue', 'sum')\n",
    ").reset_index()\n",
    "seq_summary['order_pct'] = round(seq_summary['order_count'] * 100 / len(delivered), 2)\n",
    "seq_summary"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### Step 4: Rule-Based Binned RFM Segmentation & Methodology Validation\n",
    "\n",
    "> **METHODOLOGY**: Because 97.00% of customers have Frequency = 1, using quantile cut (`pd.qcut`) on rank for Frequency artificially splits single-purchase buyers into F-scores 1 to 5 based on row position. We replace quantile cuts with **explicit rule-based Frequency bins** ($F=1$: 1 order, $F=2$: 2 orders, $F=3$: 3 orders, $F=4$: 4-5 orders, $F=5$: 6+ orders)."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "rfm_summary = rfm.groupby('rfm_segment').agg(\n",
    "    customer_count=('customer_unique_id', 'count'),\n",
    "    avg_recency_days=('recency', 'mean'),\n",
    "    avg_frequency=('frequency', 'mean'),\n",
    "    total_monetary_brl=('monetary', 'sum')\n",
    ").reset_index()\n",
    "\n",
    "rfm_summary['pct_share'] = round(rfm_summary['customer_count'] * 100 / len(rfm), 2)\n",
    "rfm_summary.sort_values(by='customer_count', ascending=False)"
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

with open(NOTEBOOKS_DIR / "03_feature_engineering.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb3, f, indent=1)

print("Notebook 03_feature_engineering.ipynb built successfully!")
