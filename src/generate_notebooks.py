import json
import os

notebooks_dir = os.path.join(os.path.dirname(__file__), "..", "notebooks")
os.makedirs(notebooks_dir, exist_ok=True)

nb1 = {
 "cells": [
  {"cell_type": "markdown", "metadata": {}, "source": ["# 01 — Data Profiling Notebook\n", "This notebook conducts initial schema audits, row counts, missing values, duplicates, and anomaly checks across raw Olist datasets."]},
  {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["import sys\n", "sys.path.append('../src')\n", "from data_quality import audit_dataset\n", "results = audit_dataset()\n"]}
 ],
 "metadata": {"language_info": {"name": "python"}},
 "nbformat": 4,
 "nbformat_minor": 2
}

nb2 = {
 "cells": [
  {"cell_type": "markdown", "metadata": {}, "source": ["# 02 — Data Cleaning Notebook\n", "Demonstrates automated data cleaning, timestamp sequence validation, missing value imputation, and category translations."]},
  {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["import sys\n", "sys.path.append('../src')\n", "from data_cleaning import clean_data\n", "cleaned_dfs = clean_data()\n", "print('Cleaned DataFrames:', list(cleaned_dfs.keys()))\n"]}
 ],
 "metadata": {"language_info": {"name": "python"}},
 "nbformat": 4,
 "nbformat_minor": 2
}

nb3 = {
 "cells": [
  {"cell_type": "markdown", "metadata": {}, "source": ["# 03 — Exploratory Data Analysis (EDA)\n", "Explores revenue distribution, delivery days, CSAT review score distribution, and category breakdowns before designing dashboards."]},
  {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["import pandas as pd\n", "import sqlite3\n", "import matplotlib.pyplot as plt\n", "import seaborn as sns\n\n", "conn = sqlite3.connect('../data/processed/olist_clean.db')\n", "orders = pd.read_sql(\"SELECT * FROM orders WHERE order_status = 'delivered'\", conn)\n", "print('Delivered orders count:', len(orders))\n", "orders.head()\n"]}
 ],
 "metadata": {"language_info": {"name": "python"}},
 "nbformat": 4,
 "nbformat_minor": 2
}

with open(os.path.join(notebooks_dir, "01_data_profiling.ipynb"), "w") as f:
    json.dump(nb1, f, indent=1)

with open(os.path.join(notebooks_dir, "02_data_cleaning.ipynb"), "w") as f:
    json.dump(nb2, f, indent=1)

with open(os.path.join(notebooks_dir, "03_eda.ipynb"), "w") as f:
    json.dump(nb3, f, indent=1)

print("Notebooks successfully generated!")
