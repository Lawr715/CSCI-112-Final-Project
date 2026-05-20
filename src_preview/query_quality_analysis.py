import boto3
import os
import matplotlib.pyplot as plt
import pandas as pd
from tabulate import tabulate
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def query_quality_analysis(genre_name):
    dynamodb = boto3.resource(
        'dynamodb',
        endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'),
        region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local')
    )
    table = dynamodb.Table('VideoGameSales')

    print(f"\n==================================================================")
    print(f"COMPLEX QUERY 3: QUALITY VS. REVENUE ANALYSIS")
    print(f"Genre: {genre_name}")
    print(f"==================================================================")

    # Query the GSI (ScoreReviewIndex) for highest-rated games
    # We want games with actual scores (score > 0)
    response = table.query(
        IndexName='ScoreReviewIndex',
        KeyConditionExpression=boto3.dynamodb.conditions.Key('genre').eq(genre_name) & 
                               boto3.dynamodb.conditions.Key('critic_score').gt(0),
        ScanIndexForward=False, # Highest scores first
        Limit=20
    )

    items = response.get('Items', [])
    if not items:
        print(f"No scored records found for genre: {genre_name}")
        return

    # Data for Tables and Charts
    data = []
    for item in items:
        data.append({
            'Title': item.get('title', 'N/A')[:30],
            'Console': item.get('console', 'N/A'),
            'Score': float(item.get('critic_score', 0)),
            'Total Sales (M)': float(item.get('total_sales', 0))
        })

    df = pd.DataFrame(data)

    # 1. Print Numerical Table (Top 5 for brevity)
    print("\nTop 5 Highest Rated Games & Their Sales Performance:")
    print(tabulate(df.head(5), headers='keys', tablefmt="grid", showindex=False))

    # 2. Create Correlation Visualization (Scatter Plot)
    plt.figure(figsize=(10, 6))
    plt.scatter(df['Score'], df['Total Sales (M)'], color='#8e44ad', s=100, alpha=0.7)
    
    # Add labels for the games
    for i, row in df.head(8).iterrows():
        plt.annotate(row['Console'], (row['Score'], row['Total Sales (M)']), 
                     textcoords="offset points", xytext=(0,10), ha='center')

    plt.xlabel('Critic Score (Out of 10)')
    plt.ylabel('Total Sales (Millions)')
    plt.title(f'Quality vs. Revenue: {genre_name} Games')
    plt.grid(True, linestyle='--', alpha=0.6)
    
    # Save visualization
    vis_dir = os.path.join(os.path.dirname(__file__), '..', 'visualizations')
    if not os.path.exists(vis_dir):
        os.makedirs(vis_dir)
    
    chart_filename = f'quality_analysis_{genre_name.replace("/", "_")}.png'
    chart_path = os.path.join(vis_dir, chart_filename)
    plt.savefig(chart_path)
    plt.close()
    print(f"\n[Chart Saved]: {chart_filename}")

    # Business Insight
    avg_sales_top = df.head(5)['Total Sales (M)'].mean()
    print("\n--- STRATEGIC QUALITY INSIGHT ---")
    print(f"Analysis: The Top 5 highest-rated {genre_name} games averaged {avg_sales_top:.2f}M in sales.")
    print(f"Goal: Target a Critic Score of {df['Score'].max()} to maximize revenue potential for new projects.")

def main():
    # Run a few examples
    for g in ["Action", "Sports", "Role-Playing"]:
        try:
            query_quality_analysis(g)
        except Exception as e:
            print(f"Error analyzing {g}: {e}")

if __name__ == "__main__":
    main()
