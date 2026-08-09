import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"

nb4 = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 04 — Exploratory Data Analysis (EDA)\n",
    "## Olist Commerce Intelligence — E-Commerce Analytics\n",
    "\n",
    "This notebook conducts exploratory data analysis across the 6 core business pillars to formulate data-backed business insights:\n",
    "1. **Section A**: Executive & Revenue Trajectory\n",
    "2. **Section B**: Customer Acquisition & Retention Dynamics\n",
    "3. **Section C**: Rule-Based RFM Segmentation Analysis\n",
    "4. **Section D**: Product Category Performance & Freight Ratios\n",
    "5. **Section E**: Seller Fulfillment Performance & Risk Matrix\n",
    "6. **Section F**: Operations Delivery Delays & Review Score Associations"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "from pathlib import Path\n",
    "import sqlite3\n",
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "\n",
    "plt.style.use('seaborn-v0_8-whitegrid')\n",
    "plt.rcParams['font.family'] = 'sans-serif'\n",
    "plt.rcParams['figure.figsize'] = (10, 5)\n",
    "\n",
    "db_path = Path('data/processed/olist_clean.db') if Path('data/processed/olist_clean.db').exists() else Path('../data/processed/olist_clean.db')\n",
    "conn = sqlite3.connect(db_path)\n",
    "print('Connected to SQLite analytical query database successfully.')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section A — Executive Overview & Revenue Trajectory"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "monthly_df = pd.read_sql('''\n",
    "SELECT \n",
    "    order_month,\n",
    "    COUNT(DISTINCT order_id) AS orders,\n",
    "    ROUND(SUM(order_revenue), 2) AS gross_revenue,\n",
    "    ROUND(AVG(order_revenue), 2) AS aov\n",
    "FROM orders \n",
    "WHERE order_status = 'delivered'\n",
    "GROUP BY order_month \n",
    "ORDER BY order_month ASC;\n",
    "''', conn)\n",
    "\n",
    "fig, ax1 = plt.subplots(figsize=(11, 5))\n",
    "ax2 = ax1.twinx()\n",
    "\n",
    "ax1.plot(monthly_df['order_month'], monthly_df['gross_revenue'] / 1e3, color='#2A6FDB', marker='o', linewidth=2.5, label='Gross Revenue (k BRL)')\n",
    "ax2.bar(monthly_df['order_month'], monthly_df['orders'], color='#00B4D8', alpha=0.3, label='Orders Count')\n",
    "\n",
    "ax1.set_xlabel('Order Month')\n",
    "ax1.set_ylabel('Gross Revenue (k BRL)', color='#2A6FDB')\n",
    "ax2.set_ylabel('Total Delivered Orders', color='#00B4D8')\n",
    "ax1.tick_params(axis='x', rotation=45)\n",
    "plt.title('Monthly Gross Revenue Trajectory & Order Volumes', fontsize=14, fontweight='bold')\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section B — Customer Acquisition & Repeat Purchase Deficit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "cust_type_df = pd.read_sql('''\n",
    "SELECT \n",
    "    buyer_type,\n",
    "    COUNT(*) AS customer_count,\n",
    "    ROUND(SUM(monetary), 2) AS total_spend\n",
    "FROM customer_rfm\n",
    "GROUP BY buyer_type;\n",
    "''', conn)\n",
    "\n",
    "plt.figure(figsize=(6, 4))\n",
    "plt.pie(cust_type_df['customer_count'], labels=cust_type_df['buyer_type'], autopct='%1.1f%%', colors=['#E74C3C', '#2ECC71'], startangle=140)\n",
    "plt.title('Customer Base Breakdown: Single-Purchase vs Repeat Buyers', fontsize=13, fontweight='bold')\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section C — Rule-Based RFM Customer Segmentation"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "rfm_df = pd.read_sql('''\n",
    "SELECT \n",
    "    rfm_segment,\n",
    "    COUNT(*) AS customer_count,\n",
    "    ROUND(SUM(monetary), 2) AS total_revenue\n",
    "FROM customer_rfm\n",
    "GROUP BY rfm_segment\n",
    "ORDER BY customer_count DESC;\n",
    "''', conn)\n",
    "\n",
    "plt.figure(figsize=(9, 4))\n",
    "sns.barplot(data=rfm_df, x='rfm_segment', y='customer_count', palette='Blues_r')\n",
    "plt.title('RFM Customer Segment Counts (Rule-Based Binned Scoring)', fontsize=14, fontweight='bold')\n",
    "plt.xlabel('RFM Segment')\n",
    "plt.ylabel('Customer Count')\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section D — Product Category Revenue & Freight Ratio"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "cat_df = pd.read_sql('''\n",
    "SELECT \n",
    "    p.product_category_name_english AS category,\n",
    "    ROUND(SUM(oi.price + oi.freight_value), 2) AS gross_revenue,\n",
    "    ROUND(SUM(oi.freight_value) * 100.0 / SUM(oi.price + oi.freight_value), 2) AS freight_ratio_pct\n",
    "FROM order_items oi\n",
    "JOIN orders o ON oi.order_id = o.order_id\n",
    "JOIN products p ON oi.product_id = p.product_id\n",
    "WHERE o.order_status = 'delivered'\n",
    "GROUP BY category\n",
    "ORDER BY gross_revenue DESC\n",
    "LIMIT 10;\n",
    "''', conn)\n",
    "\n",
    "plt.figure(figsize=(10, 4))\n",
    "sns.barplot(data=cat_df, y='category', x='gross_revenue', palette='crest')\n",
    "plt.title('Top 10 Product Categories by Gross Revenue (BRL)', fontsize=14, fontweight='bold')\n",
    "plt.xlabel('Gross Revenue (BRL)')\n",
    "plt.ylabel('Category')\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "--- \n",
    "## Section E — Operations & Logistics Delay vs Customer Review Score"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "delay_df = pd.read_sql('''\n",
    "SELECT \n",
    "    CASE \n",
    "        WHEN is_delayed = 0 THEN '01. On-Time / Early'\n",
    "        WHEN delivery_delay_days <= 3 THEN '02. Delay (1-3 Days)'\n",
    "        WHEN delivery_delay_days <= 7 THEN '03. Delay (4-7 Days)'\n",
    "        ELSE '04. Severe Delay (>7 Days)'\n",
    "    END AS delay_bucket,\n",
    "    ROUND(AVG(order_review_score), 2) AS avg_review_score\n",
    "FROM orders\n",
    "WHERE order_status = 'delivered' AND has_invalid_dates = 0 AND order_review_score IS NOT NULL\n",
    "GROUP BY delay_bucket\n",
    "ORDER BY delay_bucket ASC;\n",
    "''', conn)\n",
    "\n",
    "plt.figure(figsize=(8, 4))\n",
    "sns.barplot(data=delay_df, x='delay_bucket', y='avg_review_score', palette='Reds_r')\n",
    "plt.ylim(0, 5)\n",
    "plt.title('Association: Delivery Delay Duration vs. Average Customer Review Score', fontsize=14, fontweight='bold')\n",
    "plt.xlabel('Delivery Delay Bucket')\n",
    "plt.ylabel('Average Review Score (1-5 Stars)')\n",
    "plt.tight_layout()\n",
    "plt.show()\n",
    "conn.close()"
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

with open(NOTEBOOKS_DIR / "04_eda.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb4, f, indent=1)

print("Updated src/build_nb4.py with robust database path resolution")
