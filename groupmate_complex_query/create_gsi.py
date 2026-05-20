import boto3
import time

client = boto3.client('dynamodb')
table_name = 'video_game_sales'
index_name = 'publisher-total_sales-index'

try:
    response = client.update_table(
        TableName=table_name,
        AttributeDefinitions=[
            {'AttributeName': 'Publisher', 'AttributeType': 'S'},
            {'AttributeName': 'Total_Sales', 'AttributeType': 'N'}
        ],
        GlobalSecondaryIndexUpdates=[
            {
                'Create': {
                    'IndexName': index_name,
                    'KeySchema': [
                        {'AttributeName': 'Publisher', 'KeyType': 'HASH'},
                        {'AttributeName': 'Total_Sales', 'KeyType': 'RANGE'}
                    ],
                    'Projection': {
                        'ProjectionType': 'ALL'
                    }
                }
            }
        ]
    )
    print(f"Successfully requested index: {index_name}")
    
except Exception as e:
    print(f"Error: {e}")
    exit()

# Waiter loop: Check the status until it becomes 'ACTIVE'
print("Waiting for AWS to build the index (this takes a few minutes)...")
while True:
    table_info = client.describe_table(TableName=table_name)
    
    # Safely look for the index status
    gsi_list = table_info['Table'].get('GlobalSecondaryIndexes', [])
    target_gsi = next((gsi for gsi in gsi_list if gsi['IndexName'] == index_name), None)
    
    if target_gsi:
        status = target_gsi['IndexStatus']
        if status == 'ACTIVE':
            print("\nIndex is ACTIVE! You can now run your query script.")
            break
        else:
            print(f"Current status: {status}... checking again in 10 seconds.")
    else:
        print("Index not found yet...")
        
    time.sleep(10)