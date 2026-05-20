import boto3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def create_table():
    # Configured for LOCAL running (localhost:8000)
    dynamodb = boto3.client(
        'dynamodb',
        endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
    )

    table_name = 'VideoGameSales'
    
    # Define the 3 GSIs
    gsi1 = {
        'IndexName': 'GenreSalesIndex',
        'KeySchema': [
            {'AttributeName': 'genre', 'KeyType': 'HASH'},
            {'AttributeName': 'total_sales', 'KeyType': 'RANGE'}
        ],
        'Projection': {'ProjectionType': 'ALL'},
        'ProvisionedThroughput': {'ReadCapacityUnits': 10, 'WriteCapacityUnits': 10}
    }

    gsi2 = {
        'IndexName': 'PlatformTimelineIndex',
        'KeySchema': [
            {'AttributeName': 'console', 'KeyType': 'HASH'},
            {'AttributeName': 'release_date', 'KeyType': 'RANGE'}
        ],
        'Projection': {'ProjectionType': 'ALL'},
        'ProvisionedThroughput': {'ReadCapacityUnits': 10, 'WriteCapacityUnits': 10}
    }

    # GSI 3: Publisher comparison
    gsi3 = {
        'IndexName': 'PublisherSalesIndex',
        'KeySchema': [
            {'AttributeName': 'publisher', 'KeyType': 'HASH'},
            {'AttributeName': 'total_sales', 'KeyType': 'RANGE'}
        ],
        'Projection': {'ProjectionType': 'ALL'},
        'ProvisionedThroughput': {'ReadCapacityUnits': 10, 'WriteCapacityUnits': 10}
    }

    try:
        print(f"Creating table '{table_name}' with 3 GSIs LOCALLY...")
        dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'title', 'KeyType': 'HASH'},
                {'AttributeName': 'console', 'KeyType': 'RANGE'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'title', 'AttributeType': 'S'},
                {'AttributeName': 'console', 'AttributeType': 'S'},
                {'AttributeName': 'genre', 'AttributeType': 'S'},
                {'AttributeName': 'total_sales', 'AttributeType': 'N'},
                {'AttributeName': 'release_date', 'AttributeType': 'S'},
                {'AttributeName': 'publisher', 'AttributeType': 'S'}
            ],
            GlobalSecondaryIndexes=[gsi1, gsi2, gsi3],
            ProvisionedThroughput={
                'ReadCapacityUnits': 10,
                'WriteCapacityUnits': 10
            }
        )
        print(f"Table '{table_name}' created successfully on localhost:8000!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_table()
