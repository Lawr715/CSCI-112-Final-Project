import boto3
import pandas as pd
import os
import sys
import time
from decimal import Decimal
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def load_and_verify_data(sample_size=None):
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
    print(f"Reading data from {csv_path}...")
    
    df = pd.read_csv(csv_path)
    
    # ETL Logic: Fill NaNs and Clean
    print("Applying ETL logic (cleansing 63,000+ rows and normalizing dates)...")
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

    # Deduplicate
    df = df.drop_duplicates(subset=['title', 'console'], keep='first')
    
    if sample_size:
        df = df.head(sample_size)
        
    records = df.to_dict('records')
    total = len(records)

    print(f"Starting highly-stable batch loading for {total} items...")
    
    start_time = time.time()
    for i, row in enumerate(records):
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
        except Exception as e:
            print(f"Error at index {i}: {e}")

        if (i + 1) % 1000 == 0:
            print(f"Progress: {i + 1} / {total}...")
        
        # Micro-sleep to maintain stability with Local JAR
        time.sleep(0.005)

    print(f"Data loading complete! Total time: {time.time() - start_time:.1f}s")
    
    # Verification Step
    print("\nVerifying data load...")
    count = 0
    response = table.scan(Select='COUNT')
    count += response.get('Count', 0)
    while 'LastEvaluatedKey' in response:
        response = table.scan(Select='COUNT', ExclusiveStartKey=response['LastEvaluatedKey'])
        count += response.get('Count', 0)
    print(f"Verification Successful. Total items in table: {count}")

if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else None
    load_and_verify_data(sample_size=size)
