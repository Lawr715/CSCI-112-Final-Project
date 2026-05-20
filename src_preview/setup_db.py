import boto3
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def create_table():
    dynamodb = boto3.client(
        'dynamodb',
        endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
    )

    table_name = 'VideoGameSales'
    
    # Define the 3 GSIs
    # 1. GenreSalesIndex (PK: genre, SK: total_sales)
    # 2. PlatformTimelineIndex (PK: console, SK: release_date)
    # 3. ScoreReviewIndex (PK: genre, SK: critic_score)
    
    gsi1 = {
        'IndexName': 'GenreSalesIndex',
        'KeySchema': [
            {'AttributeName': 'genre', 'KeyType': 'HASH'},
            {'AttributeName': 'total_sales', 'KeyType': 'RANGE'}
        ],
        'Projection': {'ProjectionType': 'ALL'},
        'ProvisionedThroughput': {
            'ReadCapacityUnits': 10,
            'WriteCapacityUnits': 10
        }
    }

    gsi2 = {
        'IndexName': 'PlatformTimelineIndex',
        'KeySchema': [
            {'AttributeName': 'console', 'KeyType': 'HASH'},
            {'AttributeName': 'release_date', 'KeyType': 'RANGE'}
        ],
        'Projection': {'ProjectionType': 'ALL'},
        'ProvisionedThroughput': {
            'ReadCapacityUnits': 10,
            'WriteCapacityUnits': 10
        }
    }

    gsi3 = {
        'IndexName': 'ScoreReviewIndex',
        'KeySchema': [
            {'AttributeName': 'genre', 'KeyType': 'HASH'},
            {'AttributeName': 'critic_score', 'KeyType': 'RANGE'}
        ],
        'Projection': {'ProjectionType': 'ALL'},
        'ProvisionedThroughput': {
            'ReadCapacityUnits': 10,
            'WriteCapacityUnits': 10
        }
    }

    try:
        print(f"Creating table '{table_name}' with 3 GSIs...")
        dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'title', 'KeyType': 'HASH'},  # Partition Key
                {'AttributeName': 'console', 'KeyType': 'RANGE'} # Sort Key
            ],
            AttributeDefinitions=[
                {'AttributeName': 'title', 'AttributeType': 'S'},
                {'AttributeName': 'console', 'AttributeType': 'S'},
                {'AttributeName': 'genre', 'AttributeType': 'S'},
                {'AttributeName': 'total_sales', 'AttributeType': 'N'},
                {'AttributeName': 'release_date', 'AttributeType': 'S'},
                {'AttributeName': 'critic_score', 'AttributeType': 'N'}
            ],
            GlobalSecondaryIndexes=[gsi1, gsi2, gsi3],
            ProvisionedThroughput={
                'ReadCapacityUnits': 10,
                'WriteCapacityUnits': 10
            }
        )
        print(f"Table '{table_name}' created successfully with 3 GSIs!")
    except Exception as e:
        print(f"Error creating table: {e}")

if __name__ == "__main__":
    create_table()
