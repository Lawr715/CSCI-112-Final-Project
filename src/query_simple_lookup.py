import boto3
import os
from tabulate import tabulate
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def simple_query(title, console):
    dynamodb = boto3.resource(
        'dynamodb',
        endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
    )
    table = dynamodb.Table('VideoGameSales')

    print(f"--- Simple Query: Direct Key Lookup ---")
    print(f"Searching for: '{title}' on '{console}'\n")

    response = table.get_item(
        Key={
            'title': title,
            'console': console
        }
    )

    item = response.get('Item')
    if item:
        # Prepare table data with ALL schema columns
        table_data = [
            ["Game Title", item.get('title')],
            ["Platform/Console", item.get('console')],
            ["Genre", item.get('genre')],
            ["Publisher", item.get('publisher')],
            ["Developer", item.get('developer')],
            ["Critic Score (out of 10)", item.get('critic_score')],
            ["Total Global Sales (M)", f"{item.get('total_sales')} M"],
            ["- NA Sales (M)", item.get('na_sales')],
            ["- Japan Sales (M)", item.get('jp_sales')],
            ["- PAL (EU/AF) Sales (M)", item.get('pal_sales')],
            ["- Other (Rest of World) (M)", item.get('other_sales')],
            ["Original Release Date", item.get('release_date')],
            ["Last Database Update", item.get('last_update')]
        ]
        print(tabulate(table_data, tablefmt="grid"))
        print("\nBusiness Insight: Direct lookup provides the complete SKU data for inventory and sales tracking.")
    else:
        print("No record found.")

if __name__ == "__main__":
    # Example: GTA V on PS3
    simple_query("Grand Theft Auto V", "PS3")
