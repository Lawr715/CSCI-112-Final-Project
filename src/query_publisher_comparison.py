import boto3
from boto3.dynamodb.conditions import Key
import os
from dotenv import load_dotenv

# Load environment variables for local endpoint
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# Configured for LOCAL running (localhost:8000)
dynamodb = boto3.resource(
    'dynamodb',
    endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
    region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
)
table = dynamodb.Table('VideoGameSales')

# Matching the GSI name
index_name = 'PublisherSalesIndex'

def get_top_10_games_by_sales(publisher_name, file_handle=None):
    response = table.query(
        IndexName=index_name,
        KeyConditionExpression=Key('publisher').eq(publisher_name),
        ScanIndexForward=False, 
        Limit=10
    )
    
    items = response.get('Items', [])
    header = f"\nTop 10 Games for: {publisher_name}"
    print(header)
    if file_handle: file_handle.write(header + "\n")
    
    line = "-" * 50
    print(line)
    if file_handle: file_handle.write(line + "\n")
    
    if not items:
        msg = "No items found. Ensure the GSI exists and data is loaded."
        print(msg)
        if file_handle: file_handle.write(msg + "\n")
        return

    for item in items:
        info = f"{item['title']} ({item['console']}) - {item['total_sales']}M"
        print(info)
        if file_handle: file_handle.write(info + "\n")

if __name__ == "__main__":
    results_file = os.path.join(os.path.dirname(__file__), 'publisher_comparison_results.txt')
    
    print(f"--- Running LOCAL Comparison Analysis ---")
    print(f"Saving results to: {results_file}")
    
    with open(results_file, 'w', encoding='utf-8') as f:
        f.write("=== SONY vs MICROSOFT SALES COMPARISON (LOCAL RUN) ===\n")
        
        # Using official publisher names
        get_top_10_games_by_sales('Sony Computer Entertainment', f)
        get_top_10_games_by_sales('Microsoft Game Studios', f)
    
    print("\nLocal Experiment Complete.")