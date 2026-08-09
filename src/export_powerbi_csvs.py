"""
Module: export_powerbi_csvs.py
Description: Exports clean analytical tables from SQLite (olist_clean.db) into 
Power BI-ready CSV files inside data/processed/powerbi/ for seamless import via Get Data -> Text/CSV.
"""

from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "processed" / "olist_clean.db"
PBI_DIR = BASE_DIR / "data" / "processed" / "powerbi"

def export_powerbi_tables():
    print("=== EXPORTING POWER BI-READY CSV FILES ===")
    PBI_DIR.mkdir(parents=True, exist_ok=True)
    
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database missing at {DB_PATH}. Please run python src/db_utils.py first.")
        
    conn = sqlite3.connect(DB_PATH)
    
    tables = {
        "fact_orders": "SELECT * FROM orders;",
        "fact_order_items": "SELECT * FROM order_items;",
        "fact_order_reviews": "SELECT * FROM order_reviews;",
        "dim_customers": "SELECT * FROM customers;",
        "dim_products": "SELECT * FROM products;",
        "dim_sellers": "SELECT * FROM sellers;",
        "customer_rfm": "SELECT * FROM customer_rfm;"
    }
    
    for table_name, query in tables.items():
        df = pd.read_sql(query, conn)
        out_csv = PBI_DIR / f"{table_name}.csv"
        df.to_csv(out_csv, index=False, encoding="utf-8")
        print(f"Exported [{table_name}.csv] ({len(df):,} rows) -> {out_csv}")
        
    conn.close()
    print("=== ALL POWER BI CSV FILES EXPORTED SUCCESSFULLY ===")

if __name__ == "__main__":
    export_powerbi_tables()
