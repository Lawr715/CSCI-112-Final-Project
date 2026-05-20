import boto3
import os
import matplotlib.pyplot as plt
from tabulate import tabulate
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def get_unique_platforms(table):
    """Scan the GSI to find all unique platform names."""
    print("Discovering all unique platforms/consoles...")
    platforms = set()
    response = table.scan(
        IndexName='PlatformTimelineIndex',
        ProjectionExpression='console'
    )
    for item in response.get('Items', []):
        platforms.add(item['console'])
    
    while 'LastEvaluatedKey' in response:
        response = table.scan(
            IndexName='PlatformTimelineIndex',
            ProjectionExpression='console',
            ExclusiveStartKey=response['LastEvaluatedKey']
        )
        for item in response.get('Items', []):
            platforms.add(item['console'])
            
    sorted_platforms = sorted(list(platforms))
    print(f"Found {len(sorted_platforms)} platforms: {', '.join(sorted_platforms)}\n")
    return sorted_platforms

def query_platform_lifecycle(table, console_name, report_file=None):
    output = []
    output.append(f"\n==================================================================")
    output.append(f"PLATFORM ANALYSIS: {console_name.upper()}")
    output.append(f"==================================================================")

    response = table.query(
        IndexName='PlatformTimelineIndex',
        KeyConditionExpression=boto3.dynamodb.conditions.Key('console').eq(console_name),
        ScanIndexForward=True  # Sort chronological
    )

    items = response.get('Items', [])
    if not items:
        msg = f"No records found for platform: {console_name}"
        print(msg)
        if report_file: report_file.write(msg + "\n")
        return

    # Data aggregation by year
    year_data = {}
    for item in items:
        date_str = item.get('release_date', '1900-01-01')
        try:
            year = date_str.split('-')[-1]
            if not year.isdigit(): continue
        except: continue
            
        sales = float(item.get('total_sales', 0))
        score = float(item.get('critic_score', 0))
        
        if year not in year_data:
            year_data[year] = {'sales': 0, 'scores': [], 'count': 0}
        
        year_data[year]['sales'] += sales
        if score > 0:
            year_data[year]['scores'].append(score)
        year_data[year]['count'] += 1

    sorted_years = sorted(year_data.keys())
    sales_values = [year_data[y]['sales'] for y in sorted_years]
    avg_scores = [sum(year_data[y]['scores'])/len(year_data[y]['scores']) if year_data[y]['scores'] else 0 for y in sorted_years]

    # 1. Print Numerical Table
    results_table = []
    for y in sorted_years:
        results_table.append([
            y, 
            f"{year_data[y]['sales']:.2f} M", 
            f"{avg_scores[sorted_years.index(y)]:.1f}/10" if avg_scores[sorted_years.index(y)] > 0 else "N/A"
        ])
    output.append(tabulate(results_table, headers=["Year", "Total Sales (M)", "Avg Critic Score"], tablefmt="grid"))

    # 2. Create Dual-Axis Visualization
    fig, ax1 = plt.subplots(figsize=(12, 7))

    ax1.set_xlabel('Year')
    ax1.set_ylabel('Total Sales (Millions)', color='#16a085')
    ax1.plot(sorted_years, sales_values, marker='o', linestyle='-', color='#16a085', linewidth=3, label='Sales')
    ax1.tick_params(axis='y', labelcolor='#16a085')
    ax1.fill_between(sorted_years, sales_values, color='#16a085', alpha=0.1)

    ax2 = ax1.twinx()
    ax2.set_ylabel('Average Critic Score', color='#e67e22')
    ax2.plot(sorted_years, avg_scores, marker='s', linestyle='--', color='#e67e22', linewidth=2, label='Avg Score')
    ax2.tick_params(axis='y', labelcolor='#e67e22')
    ax2.set_ylim(0, 11)

    plt.title(f'Platform Lifecycle & Quality: {console_name}')
    fig.tight_layout()
    plt.grid(True, linestyle='--', alpha=0.3)
    
    # Save visualization
    vis_dir = os.path.join(os.path.dirname(__file__), '..', 'visualizations', 'platforms')
    if not os.path.exists(vis_dir): os.makedirs(vis_dir)
    chart_filename = f'lifecycle_{console_name.replace("/", "_")}.png'
    plt.savefig(os.path.join(vis_dir, chart_filename))
    plt.close() # CRITICAL: Free memory
    output.append(f"\n[Chart Saved]: {chart_filename}")

    # Business Insight
    if len(sales_values) > 1:
        output.append("\nSTAKEHOLDER INSIGHT:")
        peak_year = sorted_years[sales_values.index(max(sales_values))]
        output.append(f"- {console_name} software sales peaked in {peak_year}.")
        if avg_scores[-1] > avg_scores[0] and avg_scores[-1] > 0:
            output.append("- Note: Game quality increased over time as development tools matured.")
        elif avg_scores[-1] < avg_scores[0] and avg_scores[-1] > 0:
            output.append("- Note: Late-life score decline observed (typical of budget-friendly sunset years).")

    # Print to console and file
    final_text = "\n".join(output)
    print(final_text)
    if report_file:
        report_file.write(final_text + "\n\n")

def main():
    dynamodb = boto3.resource('dynamodb', endpoint_url=os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000'), region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1'), aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'local'), aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'local'))
    table = dynamodb.Table('VideoGameSales')
    
    # Ensure reports folder exists
    report_dir = os.path.join(os.path.dirname(__file__), '..', 'reports')
    if not os.path.exists(report_dir): os.makedirs(report_dir)
    report_path = os.path.join(report_dir, 'platform_lifecycle_report.txt')

    print("--- STARTING AUTOMATED PLATFORM LIFECYCLE BATCH ---")
    print(f"Saving results to: reports/platform_lifecycle_report.txt\n")

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=== VIDEO GAME DATA ANALYTICS: PLATFORM LIFECYCLE REPORT ===\n")
        platforms = get_unique_platforms(table)
        for platform in platforms:
            query_platform_lifecycle(table, platform, f)
            
    print(f"\n--- BATCH COMPLETE ---")

if __name__ == "__main__":
    main()
