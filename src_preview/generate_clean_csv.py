import pandas as pd
import os

def generate_clean_csv():
    # File paths
    raw_csv_path = os.path.join(os.path.dirname(__file__), '..', 'Video Games Sales (1980-2024) - Raw.csv')
    clean_csv_path = os.path.join(os.path.dirname(__file__), '..', 'Video Games Sales (1980-2024) - Cleaned.csv')
    
    print(f"Reading raw data from {raw_csv_path}...")
    df = pd.read_csv(raw_csv_path)
    
    # Matching the exact cleaning logic used in load_data.py
    print("Applying cleaning logic (filling NaNs and deduplicating)...")
    df = df.fillna({
        'genre': 'Unknown',
        'publisher': 'Unknown',
        'developer': 'Unknown',
        'critic_score': 0,
        'total_sales': 0,
        'na_sales': 0,
        'jp_sales': 0,
        'pal_sales': 0,
        'other_sales': 0,
        'release_date': '1900-01-01',
        'last_update': ''
    })
    
    # Deduplicate based on title and console
    df = df.drop_duplicates(subset=['title', 'console'], keep='first')
    
    print(f"Saving cleaned data to {clean_csv_path}...")
    df.to_csv(clean_csv_path, index=False)
    print("Cleaned CSV generated successfully!")

if __name__ == "__main__":
    generate_clean_csv()
