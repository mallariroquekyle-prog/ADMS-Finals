import pandas as pd
import sqlite3

def load_presentation(db_path='store_data.db'):
    conn = sqlite3.connect(db_path)
    print("--- Starting Final Load ---")

    # Read transformed tables
    df_j = pd.read_sql("SELECT * FROM transform_japan", conn)
    df_m = pd.read_sql("SELECT * FROM transform_myanmar", conn)

    # Consolidate
    final_df = pd.concat([df_j, df_m], ignore_index=True)

    # Save to Presentation Table
    final_df.to_sql('presentation_consolidated_sales', conn, if_exists='replace', index=False)
    
    # (Optional) Export to CSV for reporting
    final_df.to_csv('final_consolidated_sales.csv', index=False)

    print(f"--- Load Complete. Final dataset has {len(final_df)} rows. ---")
    conn.close()

if __name__ == "__main__":
    load_presentation()