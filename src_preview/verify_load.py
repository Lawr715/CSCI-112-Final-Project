import boto3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def verify_count():
    dynamodb = boto3.resource(
        'dynamodb',
        endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
    )
    table = dynamodb.Table('VideoGameSales')
    
    # Paginated scan to get TRUE total count
    count = 0
    response = table.scan(Select='COUNT')
    count += response.get('Count', 0)
    
    while 'LastEvaluatedKey' in response:
        response = table.scan(Select='COUNT', ExclusiveStartKey=response['LastEvaluatedKey'])
        count += response.get('Count', 0)
        
    print(f"Total items in table (True Count): {count}")

if __name__ == "__main__":
    try:
        verify_count()
    except Exception as e:
        print(f"Error: {e}")
