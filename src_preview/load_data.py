import boto3
import pandas as pd
import os
import sys
import time
from decimal import Decimal
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def load_data(sample_size=None):
    # Configure DynamoDB
    dynamodb = boto3.resource(
        'dynamodb',
        endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
    )
    table = dynamodb.Table('VideoGameSales')

    # Read CSV
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'Video Games Sales (1980-2024) - Raw.csv')
    print(f"Reading data from {csv_path}...", flush=True)
    
    df = pd.read_csv(csv_path)
    
    # Fill NaN values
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

    # DEDUPLICATE
    df = df.drop_duplicates(subset=['title', 'console'], keep='first')
    
    if sample_size:
        print(f"DEBUG: Using a sample size of {sample_size} rows for testing...", flush=True)
        df = df.head(sample_size)
        
    records = df.to_dict('records')
    total = len(records)

    print(f"Loading {total} rows using Stable Mode (non-batch)...", flush=True)
    
    start_time = time.time()
    for i, row in enumerate(records):
        for attempt in range(3):
            try:
                item = {
                    'title': str(row['title']),
                    'console': str(row['console']),
                    'genre': str(row['genre']),
                    'publisher': str(row['publisher']),
                    'developer': str(row['developer']),
                    'critic_score': Decimal(str(row['critic_score'])),
                    'total_sales': Decimal(str(row['total_sales'])),
                    'na_sales': Decimal(str(row['na_sales'])),
                    'jp_sales': Decimal(str(row['jp_sales'])),
                    'pal_sales': Decimal(str(row['pal_sales'])),
                    'other_sales': Decimal(str(row['other_sales'])),
                    'release_date': str(row['release_date']),
                    'last_update': str(row['last_update']),
                    'img': str(row['img'])
                }
                table.put_item(Item=item)
                break
            except Exception as e:
                if attempt == 2:
                    print(f"Error at index {i}: {e}", flush=True)
                time.sleep(1)

        if (i + 1) % 100 == 0:
            elapsed = time.time() - start_time
            rate = (i + 1) / elapsed
            print(f"Progress: {i + 1} / {total}. Rate: {rate:.1f} i/s", flush=True)
        
        time.sleep(0.01)

    print(f"Data loading complete! Total time: {time.time() - start_time:.1f}s", flush=True)

if __name__ == "__main__":
    # If standard execution, check for sample size
    size = int(sys.argv[1]) if len(sys.argv) > 1 else None
    load_data(sample_size=size)
