import pandas as pd
import sqlite3

def transform_data(db_path='store_data.db'):
    conn = sqlite3.connect(db_path)
    print("--- Starting Transformation ---")

    # 1. Load Data from Staging
    sales = pd.read_sql("SELECT * FROM staging_sales", conn)
    
    # Japan Dimensions
    j_items = pd.read_sql("SELECT * FROM staging_j_items", conn)
    j_branch = pd.read_sql("SELECT * FROM staging_j_branch", conn)
    j_cust = pd.read_sql("SELECT * FROM staging_j_cust", conn)
    j_pay = pd.read_sql("SELECT * FROM staging_j_pay", conn)

    # Myanmar Dimensions
    m_items = pd.read_sql("SELECT * FROM staging_m_items", conn)
    m_branch = pd.read_sql("SELECT * FROM staging_m_branch", conn)
    m_cust = pd.read_sql("SELECT * FROM staging_m_cust", conn)
    m_pay = pd.read_sql("SELECT * FROM staging_m_pay", conn)

    # --- JAPAN TRANSFORMATION ---
    # Rename columns to avoid collision during merge
    j_branch = j_branch.rename(columns={'id': 'branch_ref', 'name': 'Branch', 'city': 'City'})
    j_items = j_items.rename(columns={'id': 'item_ref', 'product_name': 'Product', 'category': 'Category'})
    j_cust = j_cust.rename(columns={'id': 'cust_ref', 'name': 'Customer'})
    j_pay = j_pay.rename(columns={'id': 'pay_ref', 'name': 'Payment_Method'})

    # Merge Sales with Japan Dimensions
    df_j = sales.merge(j_branch, left_on='branch_id', right_on='branch_ref')
    df_j = df_j.merge(j_items, left_on='product_id', right_on='item_ref')
    df_j = df_j.merge(j_cust, left_on='customer_id', right_on='cust_ref')
    df_j = df_j.merge(j_pay, left_on='payment', right_on='pay_ref')

    # Currency Conversion (JPY -> USD)
    JPY_TO_USD = 0.0067
    df_j['Total_USD'] = (df_j['quantity'] * df_j['price']) * JPY_TO_USD
    df_j['Country'] = 'Japan'

    # Select Final Columns
    japan_final = df_j[['date', 'invoice_id', 'Branch', 'City', 'Customer', 'gender', 
                        'Product', 'Category', 'quantity', 'Total_USD', 'Payment_Method', 'rating', 'Country']]

    # --- MYANMAR TRANSFORMATION ---
    # Rename columns (Myanmar items use 'name'/'type' instead of 'product_name'/'category')
    m_branch = m_branch.rename(columns={'id': 'branch_ref', 'name': 'Branch', 'city': 'City'})
    m_items = m_items.rename(columns={'id': 'item_ref', 'name': 'Product', 'type': 'Category'})
    m_cust = m_cust.rename(columns={'id': 'cust_ref', 'name': 'Customer'})
    m_pay = m_pay.rename(columns={'id': 'pay_ref', 'name': 'Payment_Method'})

    # Merge Sales with Myanmar Dimensions
    df_m = sales.merge(m_branch, left_on='branch_id', right_on='branch_ref')
    df_m = df_m.merge(m_items, left_on='product_id', right_on='item_ref')
    df_m = df_m.merge(m_cust, left_on='customer_id', right_on='cust_ref')
    df_m = df_m.merge(m_pay, left_on='payment', right_on='pay_ref')

    # Currency (Already USD)
    df_m['Total_USD'] = df_m['quantity'] * df_m['price']
    df_m['Country'] = 'Myanmar'

    # Select Final Columns
    myanmar_final = df_m[['date', 'invoice_id', 'Branch', 'City', 'Customer', 'gender', 
                          'Product', 'Category', 'quantity', 'Total_USD', 'Payment_Method', 'rating', 'Country']]

    # --- SAVE TO TRANSFORM AREA ---
    japan_final.to_sql('transform_japan', conn, if_exists='replace', index=False)
    myanmar_final.to_sql('transform_myanmar', conn, if_exists='replace', index=False)
    
    conn.close()
    print("--- Transformation Complete ---")

if __name__ == "__main__":
    transform_data()