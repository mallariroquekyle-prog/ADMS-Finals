import sqlite3
import pandas as pd
import os

def run_analytics(db_path='store_data.db'):
    # Check if DB exists
    if not os.path.exists(db_path):
        print(f"Error: Database '{db_path}' not found. Please run the ETL pipeline (extract, transform, load) first.")
        return

    conn = sqlite3.connect(db_path)
    print(f"--- Connecting to {db_path} ---")

    try:
        # 1. Target the specific presentation table defined in load.py
        target_table = 'presentation_consolidated_sales'
        
        # Verify table exists
        query_check = f"SELECT name FROM sqlite_master WHERE type='table' AND name='{target_table}';"
        if pd.read_sql(query_check, conn).empty:
            print(f"Error: Table '{target_table}' not found.")
            # Fallback: List available tables to help debug
            all_tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", conn)
            print(f"Available tables: {all_tables['name'].tolist()}")
            conn.close()
            return

        print(f"--- Found Table: '{target_table}' ---")
        
        # Load data into Pandas
        df = pd.read_sql(f"SELECT * FROM {target_table}", conn)
        
        # Ensure date column is datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])

    except Exception as e:
        print(f"Error reading database: {e}")
        conn.close()
        return

    print(f"--- Dataset Loaded: {len(df)} rows ---\n")

    # --- GENERATING 5 INSIGHTS ---

    # Insight 1: Total Revenue by Country
    print("1. Total Sales (USD) by Country:")
    if 'Country' in df.columns and 'Total_USD' in df.columns:
        print(df.groupby('Country')['Total_USD'].sum().apply(lambda x: f"${x:,.2f}"))
    else:
        print("   (Columns 'Country' or 'Total_USD' missing)")
    print("-" * 40)

    # Insight 2: Top Selling Product Categories
    print("2. Top 3 Best-Selling Categories (by Quantity):")
    if 'Category' in df.columns and 'quantity' in df.columns:
        print(df.groupby('Category')['quantity'].sum().sort_values(ascending=False).head(3))
    else:
        print("   (Columns 'Category' or 'quantity' missing)")
    print("-" * 40)

    # Insight 3: Sales by Gender
    print("3. Sales Distribution by Gender:")
    if 'gender' in df.columns:
        print(df.groupby('gender')['Total_USD'].sum().apply(lambda x: f"${x:,.2f}"))
    else:
        print("   (Column 'gender' missing)")
    print("-" * 40)

    # Insight 4: Average Customer Rating per Branch
    print("4. Average Customer Rating by Branch:")
    if 'Branch' in df.columns and 'rating' in df.columns:
        print(df.groupby('Branch')['rating'].mean().round(2).sort_values(ascending=False))
    else:
        print("   (Columns 'Branch' or 'rating' missing)")
    print("-" * 40)

    # Insight 5: Payment Method Preferences
    print("5. Most Popular Payment Method:")
    if 'Payment_Method' in df.columns:
        # Use idxmax() to get just the name, or head(1) to see the count
        top_payment = df['Payment_Method'].value_counts().head(1)
        print(f"{top_payment.index[0]} (Count: {top_payment.values[0]})")
    else:
        print("   (Column 'Payment_Method' missing)")
    print("-" * 40)

    conn.close()

if __name__ == "__main__":
    run_analytics()