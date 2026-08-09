"""
Module: data_quality.py
Description: Performs automated Data Quality Audit across all 9 Olist dataset tables.
Generates an HTML Data Quality Report saved in reports/data_quality_report.html.
"""

import os
import pandas as pd
import numpy as np

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
REPORT_PATH = os.path.join(os.path.dirname(__file__), "..", "reports", "data_quality_report.html")

RAW_FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}

def audit_dataset():
    print("=== STARTING DATA QUALITY AUDIT ===")
    audit_results = []
    
    dataframes = {}
    for table_name, file_name in RAW_FILES.items():
        file_path = os.path.join(DATA_DIR, file_name)
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            dataframes[table_name] = df
            
            # Metrics
            row_count = len(df)
            col_count = len(df.columns)
            dup_rows = df.duplicated().sum()
            missing_total = df.isnull().sum().sum()
            cols_with_null = [col for col in df.columns if df[col].isnull().sum() > 0]
            
            audit_results.append({
                "Table": table_name,
                "File": file_name,
                "Rows": row_count,
                "Columns": col_count,
                "Duplicate Rows": dup_rows,
                "Missing Cells": missing_total,
                "Columns with Missing Values": ", ".join(cols_with_null) if cols_with_null else "None"
            })
            print(f"[{table_name}] Rows: {row_count:,} | Cols: {col_count} | Duplicates: {dup_rows} | Missing: {missing_total}")
        else:
            print(f"WARNING: File {file_name} not found!")

    # Timestamp Logic Audit in Orders table
    orders_df = dataframes.get("orders")
    date_issues = []
    if orders_df is not None:
        date_cols = [
            'order_purchase_timestamp', 'order_approved_at', 
            'order_delivered_carrier_date', 'order_delivered_customer_date', 
            'order_estimated_delivery_date'
        ]
        for col in date_cols:
            orders_df[col] = pd.to_datetime(orders_df[col], errors='coerce')
        
        # Check invalid timeline: Delivered date < Purchase date
        invalid_delivery = orders_df[orders_df['order_delivered_customer_date'] < orders_df['order_purchase_timestamp']]
        date_issues.append(f"Invalid delivery timeline (Delivered < Purchased): {len(invalid_delivery)} records")
        
        # Check invalid timeline: Delivered date < Carrier date
        invalid_carrier = orders_df[orders_df['order_delivered_customer_date'] < orders_df['order_delivered_carrier_date']]
        date_issues.append(f"Invalid carrier timeline (Delivered < Carrier handover): {len(invalid_carrier)} records")

    # Orphan Records Audit (FK integrity check)
    items_df = dataframes.get("order_items")
    orphan_items = 0
    if orders_df is not None and items_df is not None:
        orphan_items = len(items_df[~items_df['order_id'].isin(orders_df['order_id'])])

    # Generate HTML Report
    generate_html_report(audit_results, date_issues, orphan_items)
    return audit_results

def generate_html_report(audit_results, date_issues, orphan_items):
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    
    table_rows_html = ""
    for res in audit_results:
        table_rows_html += f"""
        <tr>
            <td><b>{res['Table']}</b></td>
            <td><code>{res['File']}</code></td>
            <td>{res['Rows']:,}</td>
            <td>{res['Columns']}</td>
            <td>{res['Duplicate Rows']}</td>
            <td>{res['Missing Cells']:,}</td>
            <td><small>{res['Columns with Missing Values']}</small></td>
        </tr>
        """

    date_issues_html = "".join([f"<li>{issue}</li>" for issue in date_issues])

    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Olist Data Quality Audit Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; margin: 40px; background-color: #f8f9fa; color: #333; }}
        h1 {{ color: #1a252f; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #2c3e50; margin-top: 30px; }}
        table {{ width: 100%; border-collapse: collapse; background: #fff; box-shadow: 0 2px 5px rgba(0,0,0,0.05); margin-top: 15px; }}
        th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background-color: #3498db; color: white; text-transform: uppercase; font-size: 12px; letter-spacing: 0.5px; }}
        tr:hover {{ background-color: #f1f1f1; }}
        .badge-warning {{ background-color: #f39c12; color: white; padding: 4px 8px; border-radius: 4px; font-weight: bold; }}
        .badge-success {{ background-color: #2ecc71; color: white; padding: 4px 8px; border-radius: 4px; font-weight: bold; }}
        .card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); margin-bottom: 20px; }}
    </style>
</head>
<body>
    <h1>Olist E-Commerce — Data Quality Audit Report</h1>
    <p>Automated data quality check executed across raw datasets.</p>
    
    <div class="card">
        <h2>Summary Table Audit</h2>
        <table>
            <thead>
                <tr>
                    <th>Table Name</th>
                    <th>File Name</th>
                    <th>Row Count</th>
                    <th>Columns</th>
                    <th>Duplicate Rows</th>
                    <th>Missing Values</th>
                    <th>Columns with Missing Data</th>
                </tr>
            </thead>
            <tbody>
                {table_rows_html}
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Data Integrity & Anomaly Checks</h2>
        <ul>
            {date_issues_html}
            <li>Orphan Order Items (Items with no parent order_id): <b>{orphan_items}</b> records</li>
        </ul>
    </div>
</body>
</html>
"""
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Data Quality Report successfully saved to: {REPORT_PATH}")

if __name__ == "__main__":
    audit_dataset()
