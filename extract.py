import pandas as pd
import sqlite3
import os

def extract_to_staging(db_path='store_data.db'):
    conn = sqlite3.connect(db_path)
    
    # List of files to load
    files = {
        'staging_sales': 'sales_data.csv',
        'staging_j_items': 'japan_items.csv',
        'staging_j_branch': 'japan_branch.csv',
        'staging_j_cust': 'japan_Customers.csv',
        'staging_j_pay': 'japan_payment.csv',
        'staging_m_items': 'myanmar_items.csv',
        'staging_m_branch': 'myanmar_branch.csv',
        'staging_m_cust': 'myanmar_customers.csv',
        'staging_m_pay': 'myanmar_payment.csv'
    }

    print("--- Starting Extraction ---")
    for table_name, file_name in files.items():
        if os.path.exists(file_name):
            # Load CSV
            df = pd.read_csv(file_name)
            
            # Basic Cleaning: Remove single quotes from column headers if present
            df.columns = [c.replace("'", "").strip() for c in df.columns]
            
            # Save to SQLite
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            print(f"Loaded {file_name} into table '{table_name}'")
        else:
            print(f"Warning: File {file_name} not found.")
            
    conn.close()
    print("--- Extraction Complete ---")

if __name__ == "__main__":
    extract_to_staging()