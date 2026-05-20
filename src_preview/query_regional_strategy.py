import boto3
import os
import matplotlib.pyplot as plt
from tabulate import tabulate
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def get_unique_genres(table):
    """Scan the GSI to find all unique genre names."""
    print("Discovering unique genres in database...")
    genres = set()
    response = table.scan(
        IndexName='GenreSalesIndex',
        ProjectionExpression='genre'
    )
    for item in response.get('Items', []):
        genres.add(item['genre'])
    
    while 'LastEvaluatedKey' in response:
        response = table.scan(
            IndexName='GenreSalesIndex',
            ProjectionExpression='genre',
            ExclusiveStartKey=response['LastEvaluatedKey']
        )
        for item in response.get('Items', []):
            genres.add(item['genre'])
            
    sorted_genres = sorted(list(genres))
    print(f"Found {len(sorted_genres)} genres: {', '.join(sorted_genres)}\n")
    return sorted_genres

def calculate_genre_totals(table, genre_name):
    """Query the entire partition to calculate the GRAND TOTAL revenue for this genre."""
    na_total = 0
    jp_total = 0
    pal_total = 0
    other_total = 0
    
    response = table.query(
        IndexName='GenreSalesIndex',
        KeyConditionExpression=boto3.dynamodb.conditions.Key('genre').eq(genre_name),
        ProjectionExpression='na_sales, jp_sales, pal_sales, other_sales'
    )
    
    while True:
        items = response.get('Items', [])
        for i in items:
            na_total += float(i.get('na_sales', 0))
            jp_total += float(i.get('jp_sales', 0))
            pal_total += float(i.get('pal_sales', 0))
            other_total += float(i.get('other_sales', 0))
        
        if 'LastEvaluatedKey' in response:
            response = table.query(
                IndexName='GenreSalesIndex',
                KeyConditionExpression=boto3.dynamodb.conditions.Key('genre').eq(genre_name),
                ProjectionExpression='na_sales, jp_sales, pal_sales, other_sales',
                ExclusiveStartKey=response['LastEvaluatedKey']
            )
        else:
            break
            
    return na_total, jp_total, pal_total, other_total

def query_regional_strategy(table, genre_name, report_file=None):
    output = []
    output.append(f"\n==================================================================")
    output.append(f"MARKET ANALYSIS: {genre_name.upper()}")
    output.append(f"==================================================================")

    # 1. Calculate Grand Totals for the whole genre
    na_grand, jp_grand, pal_grand, other_grand = calculate_genre_totals(table, genre_name)
    global_grand = na_grand + jp_grand + pal_grand + other_grand

    # 2. Get Top 5 games for specific comparison
    response = table.query(
        IndexName='GenreSalesIndex',
        KeyConditionExpression=boto3.dynamodb.conditions.Key('genre').eq(genre_name),
        ScanIndexForward=False,  # Highest sales first
        Limit=5
    )

    items = response.get('Items', [])
    if not items:
        msg = f"No records found for genre: {genre_name}"
        print(msg)
        if report_file: report_file.write(msg + "\n")
        return

    # Data for Tables and Charts
    results_table = []
    titles = []
    na_top5 = []
    jp_top5 = []
    pal_top5 = []
    other_top5 = []
    
    for item in items:
        title = item.get('title', 'N/A')
        console = item.get('console', 'N/A')
        na = float(item.get('na_sales', 0))
        jp = float(item.get('jp_sales', 0))
        pal = float(item.get('pal_sales', 0))
        other = float(item.get('other_sales', 0))
        total = float(item.get('total_sales', 0))

        short_label = f"{title[:10]}.. ({console})"
        titles.append(short_label)
        na_top5.append(na)
        jp_top5.append(jp)
        pal_top5.append(pal)
        other_top5.append(other)

        results_table.append([title, console, na, jp, pal, other, total])

    # Append Header and the Grand Totals row to the table
    output.append("\n--- TOP 5 INDUSTRY TITLES ---")
    headers = ["Title", "Console", "NA (M)", "JP (M)", "PAL (M)", "Other (M)", "Total (M)"]
    output.append(tabulate(results_table, headers=headers, tablefmt="grid"))
    
    output.append("\n--- MARKET SIZE FOR ALL " + genre_name.upper() + " GAMES ---")
    totals_table = [["TOTAL GENRE REVENUE", f"{na_grand:.2f} M", f"{jp_grand:.2f} M", f"{pal_grand:.2f} M", f"{other_grand:.2f} M", f"{global_grand:.2f} M"]]
    output.append(tabulate(totals_table, headers=["Description", "NA Total", "JP Total", "PAL Total", "Other Total", "GLOBAL TOTAL"], tablefmt="presto"))

    # 3. Create Visualization (Top 5 comparison remains the focus)
    plt.figure(figsize=(14, 8))
    x = range(len(titles))
    width = 0.20

    plt.bar([i - 1.5*width for i in x], na_top5, width=width, label='NA Sales', color='#3498db')
    plt.bar([i - 0.5*width for i in x], jp_top5, width=width, label='JP Sales', color='#f1c40f')
    plt.bar([i + 0.5*width for i in x], pal_top5, width=width, label='PAL Sales', color='#e74c3c')
    plt.bar([i + 1.5*width for i in x], other_top5, width=width, label='Other Sales', color='#2ecc71')

    plt.xlabel('Game Title (Console)')
    plt.ylabel('Sales in Millions')
    plt.title(f'Regional Strategy: Top 5 {genre_name} Titles')
    plt.xticks(x, titles, rotation=25)
    plt.legend()
    plt.tight_layout()

    # Save visualization
    vis_dir = os.path.join(os.path.dirname(__file__), '..', 'visualizations')
    if not os.path.exists(vis_dir): os.makedirs(vis_dir)
    
    chart_filename = f'regional_strategy_{genre_name.replace("/", "_")}.png'
    plt.savefig(os.path.join(vis_dir, chart_filename))
    plt.close()
    output.append(f"\n[Chart Saved]: {chart_filename}")

    # Business Insight logic - Based on Top 5 Average
    avg_na = sum(na_top5) / len(na_top5)
    avg_jp = sum(jp_top5) / len(jp_top5)
    avg_pal = sum(pal_top5) / len(pal_top5)
    avg_other = sum(other_top5) / len(other_top5)
    
    regions = {"North America": avg_na, "Japan": avg_jp, "Europe & Africa (PAL)": avg_pal, "Rest of World (Other)": avg_other}
    top_region = max(regions, key=regions.get)
    
    output.append("\n--- STRATEGIC INSIGHT ---")
    output.append(f"Primary Market: {top_region}")
    if top_region == "North America":
        output.append(f"Recommendation: {genre_name} is strongest in NA. Focus on major US/Canada marketing beats.")
    elif top_region == "Japan":
        output.append(f"Recommendation: {genre_name} is a Japanese powerhouse. Prioritize handheld optimization.")
    elif top_region == "Europe & Africa (PAL)":
        output.append(f"Recommendation: {genre_name} dominates the PAL regions. Focus on localized European distribution.")
    else:
        output.append(f"Recommendation: {genre_name} has massive 'Other' appeal. Research emerging markets.")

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
    report_path = os.path.join(report_dir, 'regional_strategy_report.txt')
    
    print("--- STARTING COMPREHENSIVE MARKET ANALYSIS (TOTAL AGGREGATION) ---")
    print(f"Saving results to: reports/regional_strategy_report.txt\n")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=== VIDEO GAME DATA ANALYTICS: REGIONAL MARKET REPORT ===\n")
        genres = get_unique_genres(table)
        for genre in genres:
            query_regional_strategy(table, genre, f)
            
    print(f"\n--- ANALYSIS COMPLETE ---")

if __name__ == "__main__":
    main()
