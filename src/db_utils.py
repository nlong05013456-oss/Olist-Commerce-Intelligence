"""
Module: db_utils.py
Description: Database Utility to create SQLite database (olist_clean.db) and load
cleaned, feature-engineered analytical tables for synchronous SQL querying.
Uses portable relative paths.
"""

from pathlib import Path
import sqlite3
import pandas as pd
from data_cleaning import clean_data
from feature_engineering import create_features

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "processed" / "olist_clean.db"

def build_database():
    print("=== BUILDING SQLITE DATABASE (olist_clean.db) ===")
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Remove existing DB to ensure clean build
    if DB_PATH.exists():
        try:
            DB_PATH.unlink()
        except Exception as e:
            print(f"Warning: Could not remove old DB file: {e}")
        
    cleaned_dfs = clean_data()
    engineered_dfs = create_features(cleaned_dfs)
    
    conn = sqlite3.connect(DB_PATH)
    
    # Export DataFrames to SQLite analytical tables
    tables_to_export = {
        "orders": engineered_dfs["orders"],
        "order_items": engineered_dfs["order_items"],
        "products": engineered_dfs["products"],
        "customers": engineered_dfs["customers"],
        "sellers": engineered_dfs["sellers"],
        "order_payments": engineered_dfs["order_payments"],
        "order_reviews_raw": engineered_dfs["order_reviews_raw"],
        "order_reviews": engineered_dfs["order_reviews_agg"], # Deduplicated 1-to-1 review table
        "customer_rfm": engineered_dfs["customer_rfm"]
    }
    
    for table_name, df in tables_to_export.items():
        df_copy = df.copy()
        for col in df_copy.columns:
            if pd.api.types.is_datetime64_any_dtype(df_copy[col]):
                df_copy[col] = df_copy[col].dt.strftime('%Y-%m-%d %H:%M:%S')
            elif isinstance(df_copy[col].dtype, pd.PeriodDtype):
                df_copy[col] = df_copy[col].astype(str)
                
        df_copy.to_sql(table_name, conn, if_exists="replace", index=False)
        print(f"Table [{table_name}] written with {len(df_copy):,} rows.")
        
    # Create indexes for SQL performance
    cursor = conn.cursor()
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_order_id ON orders(order_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_order_items_seller_id ON order_items(seller_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON order_items(product_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_unique_id ON customers(customer_unique_id);")
    
    conn.commit()
    conn.close()
    print(f"Database successfully generated at: {DB_PATH}")

if __name__ == "__main__":
    build_database()
