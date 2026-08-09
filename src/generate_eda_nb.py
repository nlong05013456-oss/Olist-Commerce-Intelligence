import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)

eda_nb = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# 03 — Exploratory Data Analysis (EDA)\n",
    "## Olist Commerce Intelligence — E-Commerce Business & Customer Analytics\n",
    "\n",
    "This notebook conducts exploratory data analysis across the 5 core business pillars:\n",
    "1. **Executive Revenue & Growth Trends**\n",
    "2. **Geographical Distribution (State Level)**\n",
    "3. **Customer Acquisition vs Retention (Repeat Rate)**\n",
    "4. **Rule-Based RFM Segmentation**\n",
    "5. **Logistics Shipping Delays vs. Customer Review Score**"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import sqlite3\n",
    "import pandas as pd\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "from pathlib import Path\n",
    "\n",
    "# Set visual style\n",
    "plt.style.use('seaborn-v0_8-whitegrid')\n",
    "plt.rcParams['font.family'] = 'sans-serif'\n",
    "plt.rcParams['figure.figsize'] = (10, 5)\n",
    "\n",
    "db_path = Path('../data/processed/olist_clean.db')\n",
    "conn = sqlite3.connect(db_path)\n",
    "print('Connected to clean database successfully.')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### 1. Monthly Revenue & Order Volume Trends"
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
    "    ROUND(SUM(order_revenue), 2) AS gross_revenue\n",
    "FROM orders \n",
    "WHERE order_status = 'delivered'\n",
    "GROUP BY order_month \n",
    "ORDER BY order_month ASC;\n",
    "''', conn)\n",
    "\n",
    "fig, ax1 = plt.subplots()\n",
    "ax2 = ax1.twinx()\n",
    "\n",
    "ax1.plot(monthly_df['order_month'], monthly_df['gross_revenue'] / 1e3, color='#2A6FDB', marker='o', linewidth=2.5, label='Revenue (k BRL)')\n",
    "ax2.bar(monthly_df['order_month'], monthly_df['orders'], color='#00B4D8', alpha=0.3, label='Orders Count')\n",
    "\n",
    "ax1.set_xlabel('Order Month')\n",
    "ax1.set_ylabel('Gross Revenue (k BRL)', color='#2A6FDB')\n",
    "ax2.set_ylabel('Total Delivered Orders', color='#00B4D8')\n",
    "ax1.tick_params(axis='x', rotation=45)\n",
    "plt.title('Monthly Gross Revenue & Delivered Order Trends', fontsize=14, fontweight='bold')\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### 2. Geographic State Gross Revenue Share (São Paulo Dominance)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "state_df = pd.read_sql('''\n",
    "SELECT \n",
    "    c.customer_state,\n",
    "    ROUND(SUM(o.order_revenue), 2) AS gross_revenue\n",
    "FROM orders o\n",
    "JOIN customers c ON o.customer_id = c.customer_id\n",
    "WHERE o.order_status = 'delivered'\n",
    "GROUP BY c.customer_state\n",
    "ORDER BY gross_revenue DESC\n",
    "LIMIT 10;\n",
    "''', conn)\n",
    "\n",
    "sns.barplot(data=state_df, x='customer_state', y='gross_revenue', palette='Blues_r')\n",
    "plt.title('Top 10 Brazilian States by Gross Revenue Contribution (BRL)', fontsize=14, fontweight='bold')\n",
    "plt.xlabel('Customer State')\n",
    "plt.ylabel('Gross Revenue (BRL)')\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "### 3. Rule-Based RFM Segmentation Distribution"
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
    "    COUNT(*) AS customer_count\n",
    "FROM customer_rfm\n",
    "GROUP BY rfm_segment\n",
    "ORDER BY customer_count DESC;\n",
    "''', conn)\n",
    "\n",
    "plt.figure(figsize=(8, 4))\n",
    "sns.barplot(data=rfm_df, x='rfm_segment', y='customer_count', palette='viridis')\n",
    "plt.title('Customer RFM Segmentation Breakdown', fontsize=14, fontweight='bold')\n",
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
    "### 4. Shipping Delay Severity vs. Average Customer Review Score"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "delay_review_df = pd.read_sql('''\n",
    "SELECT \n",
    "    CASE \n",
    "        WHEN is_delayed = 0 THEN 'On-Time / Early'\n",
    "        WHEN delivery_delay_days <= 3 THEN 'Minor Delay (1-3 Days)'\n",
    "        WHEN delivery_delay_days <= 7 THEN 'Moderate Delay (4-7 Days)'\n",
    "        ELSE 'Severe Delay (>7 Days)'\n",
    "    END AS delay_bucket,\n",
    "    ROUND(AVG(order_review_score), 2) AS avg_review_score\n",
    "FROM orders\n",
    "WHERE order_status = 'delivered' AND has_invalid_dates = 0 AND order_review_score IS NOT NULL\n",
    "GROUP BY delay_bucket\n",
    "ORDER BY delay_bucket ASC;\n",
    "''', conn)\n",
    "\n",
    "sns.barplot(data=delay_review_df, x='delay_bucket', y='avg_review_score', palette='Reds_r')\n",
    "plt.ylim(0, 5)\n",
    "plt.title('Average Customer Review Score by Shipping Delay Bucket', fontsize=14, fontweight='bold')\n",
    "plt.xlabel('Delivery Delay Severity')\n",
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

with open(NOTEBOOKS_DIR / "03_eda.ipynb", "w", encoding="utf-8") as f:
    json.dump(eda_nb, f, indent=1)

print("Notebook 03_eda.ipynb successfully updated!")
