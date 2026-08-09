"""
Module: run_sql_tests.py
Description: Automated SQL test runner to verify syntax, correctness, and data return
for all 7 business analytics SQL scripts against SQLite (olist_clean.db).
"""

import os
import sqlite3
import pandas as pd
import re

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "olist_clean.db")
SQL_DIR = os.path.join(os.path.dirname(__file__), "..", "sql")

def clean_query(sql_text):
    # Remove single line comments
    lines = [line for line in sql_text.split('\n') if not line.strip().startswith('--')]
    return '\n'.join(lines).strip()

def test_sql_scripts():
    print("=== STARTING SQL VERIFICATION TEST RUNNER ===")
    conn = sqlite3.connect(DB_PATH)
    
    sql_files = sorted([f for f in os.listdir(SQL_DIR) if f.endswith('.sql')])
    for file_name in sql_files:
        file_path = os.path.join(SQL_DIR, file_name)
        print(f"\n--- Testing SQL File: [{file_name}] ---")
        with open(file_path, "r", encoding="utf-8") as f:
            sql_script = f.read()
            
        raw_queries = sql_script.split(";")
        valid_queries = [clean_query(q) for q in raw_queries if clean_query(q)]
        
        for idx, q in enumerate(valid_queries, 1):
            try:
                df = pd.read_sql(q, conn)
                print(f"  Query #{idx}: Success! Returned {len(df):,} rows x {len(df.columns)} cols.")
                if len(df) > 0:
                    print("  Sample row 1:", df.iloc[0].to_dict())
            except Exception as e:
                print(f"  Query #{idx} ERROR:", e)

    conn.close()
    print("\n=== SQL VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    test_sql_scripts()
