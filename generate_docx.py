import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_code_block(doc, code_text):
    p = doc.add_paragraph()
    run = p.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    p.paragraph_format.left_indent = Inches(0.5)

def get_code_snippet(filepath, start_keyword, end_keyword=None, lines_count=None):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        start_idx = -1
        for i, line in enumerate(lines):
            if start_keyword in line:
                start_idx = i
                break
                
        if start_idx == -1:
            return f"# Could not find keyword '{start_keyword}' in {filepath}"
            
        if end_keyword:
            end_idx = -1
            for i in range(start_idx, len(lines)):
                if end_keyword in lines[i]:
                    end_idx = i
                    break
            if end_idx != -1:
                return "".join(lines[start_idx:end_idx+1])
                
        if lines_count:
            return "".join(lines[start_idx:start_idx+lines_count])
            
        return "".join(lines[start_idx:start_idx+20])
    except Exception as e:
        return f"# Error reading {filepath}: {str(e)}"

def add_image_with_caption(doc, img_path, caption):
    if os.path.exists(img_path):
        doc.add_picture(img_path, width=Inches(5.5))
        last_paragraph = doc.paragraphs[-1]
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c = doc.add_paragraph()
        run = c.add_run(f"Figure: {caption}")
        run.italic = True
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph(f"[Image Missing: {img_path}]")

def create_report():
    doc = Document()
    
    # Title
    title = doc.add_heading('CSCI 112 Final Project Report: Video Game Sales Analytics using DynamoDB', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Authors
    authors = doc.add_paragraph('Group Members: Leda, Marino, Wood')
    authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Abstract
    doc.add_heading('Abstract', level=1)
    doc.add_paragraph(
        "This project discusses an in-depth Video Game Sales dataset to identify some strategic business knowledge about "
        "the regional market preferences and the hardware platform lifecycle. Amazon DynamoDB is our NoSQL database engine "
        "because it has very performant Global Secondary Indexes (GSIs) to enable us to convert a large, flat dataset into "
        "highly optimized querying structures. Using a mixture of straightforward point-read lookups and more complex analytical "
        "queries, we show how a NoSQL partition and sort key structure can be used to perform large scale exploratory data analysis "
        "without full-table scans, which can be costly. Our results undermine the conventional global release strategies by "
        "showing that certain genres are strongly geographically located and we chart the precise life cycle curves of iconic "
        "hardware platforms to establish the correlation between hardware sales and software attachment rates throughout time."
    )
    
    # Section 1
    doc.add_heading('1. Dataset Selection and Description', level=1)
    doc.add_heading('1.1 Description and Structure', level=2)
    doc.add_paragraph(
        "The data to be used in this project is the Video Game Sales and Rating Dataset, which was obtained in authoritative "
        "data repositories (such as Kaggle). This dataset is a complete historical register, with 63,791 distinct records. "
        "All of the records are filled with historical video game sales, critical reception and release metadata across more "
        "than forty years of the gaming industry."
    )
    doc.add_paragraph(
        "This amount of data and its dimensionality is a perfect fit to NoSQL modeling. It takes into account different aspects "
        "of the industry, such as:"
    )
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Name: ").bold = True
    p.add_run("title (String), console (String).")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Categorical Data: ").bold = True
    p.add_run("genre (String), publisher (String), developer (String)")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Temporal Data: ").bold = True
    p.add_run("release date (String, normalized to DD-MM-YYYY format to allow uniform parsing)")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Quantitative Measures: ").bold = True
    p.add_run("critic_score (Number), total sales (Number) and regional sales breakdowns (na sales, eu sales, jp sales, other sales).")
    
    doc.add_paragraph("Dataset Link: [Insert your Kaggle or Dataset source link here]")
    
    doc.add_heading('1.2 Snapshot Sample', level=2)
    doc.add_paragraph("Below is a representative snapshot of the dataset schema showing the relevant columns and sample rows:")
    
    cols = ['title', 'console', 'genre', 'publisher', 'release_date', 'critic_score', 'na_sales', 'jp_sales', 'pal_sales', 'other_sales', 'total_sales']
    table = doc.add_table(rows=1, cols=len(cols))
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    for i, col_name in enumerate(cols):
        hdr_cells[i].text = col_name
    
    row_data = [
        ['Grand Theft Auto V', 'PS3', 'Action', 'Rockstar', '17-09-2013', '9.7', '7.02', '0.98', '9.09', '3.23', '20.32'],
        ['Wii Sports', 'Wii', 'Sports', 'Nintendo', '19-11-2006', '7.6', '41.36', '3.77', '29.02', '8.75', '82.90'],
        ['Final Fantasy VII', 'PS', 'RPG', 'Square', '31-01-1997', '9.2', '3.01', '3.28', '2.47', '0.96', '9.72']
    ]
    for data in row_data:
        row_cells = table.add_row().cells
        for j, val in enumerate(data):
            row_cells[j].text = val

    doc.add_paragraph("")
    p = doc.add_paragraph("Multi-region granularity enables stronger strategic analysis compared to global-only metrics.")
    p.italic = True
            
    # Section 2
    doc.add_heading('2. Database Choice and Data Model Design', level=1)
    doc.add_heading('2.1 Database Choice', level=2)
    doc.add_paragraph(
        "Amazon DynamoDB is the NoSQL database system that we have chosen. To ensure strict control of development and prevent "
        "the costs of cloud provision in the course of the experimental stage, we installed DynamoDB Local through a manual JAR "
        "configuration. DynamoDB was selected instead of document-oriented databases such as MongoDB since it imposes a query-first "
        "design philosophy. The data model in DynamoDB has to be explicitly designed to the access patterns (queries) but not "
        "the natural form of data, so that our analytics are highly tuned to read performance on a vast scale."
    )
    
    doc.add_heading('2.2 Data Model Structure', level=2)
    doc.add_paragraph(
        "Since DynamoDB does not support the traditional Entity-Relationship (ER) model which uses the SQL JOINs that are compute "
        "intensive, our data model will be based on Adjacency List, single table design. This table alone is extensively augmented "
        "with the aid of Global Secondary Indexes (GSIs) to meet our specific patterns of analytical access without causing "
        "complete table scans."
    )
    
    doc.add_paragraph("Base Table: VideoGameSales", style='List Bullet')
    doc.add_paragraph("Partition Key (PK): title (String)\nSort Key (SK): console (String)", style='List Continue')
    
    doc.add_paragraph("GSI 1: GenreSalesIndex (Used for Regional Strategy Analysis)", style='List Bullet')
    doc.add_paragraph("PK: genre (String)\nSK: total_sales (Number)", style='List Continue')
    
    doc.add_paragraph("GSI 2: PlatformTimelineIndex (Used for Platform Lifecycle Analysis)", style='List Bullet')
    doc.add_paragraph("PK: console (String)\nSK: release_date (String)", style='List Continue')
    
    # GSI 3 removed as requested
    
    doc.add_heading('2.3 Justification and Sample Document', level=2)
    doc.add_paragraph(
        "The base table has a composite primary key (title + console) that provides absolute uniqueness. This is essential since "
        "in the gaming business, one intellectual property (e.g. 'Call of Duty') is often published on multiple hardware platforms "
        "at the same time, producing unique sales data on each SKU."
    )
    doc.add_paragraph(
        "Our analytical queries are limited to the GSIs. A Scan operation would be heavily penalized to query the base table "
        "by genres or console (with 63,791 items in the table). When we project our attributes into GSIs we are able to run "
        "specific partition queries (with the basic Query operation) which take just a few milliseconds to solve, no matter "
        "how large the tables are."
    )
    
    doc.add_paragraph("Sample Document (JSON representation in DynamoDB):")
    json_sample = '''{
  "title": {"S": "Wii Sports"},
  "console": {"S": "Wii"},
  "genre": {"S": "Sports"},
  "publisher": {"S": "Nintendo"},
  "developer": {"S": "Nintendo EAD"},
  "critic_score": {"N": "7.6"},
  "total_sales": {"N": "82.9"},
  "na_sales": {"N": "41.36"},
  "eu_sales": {"N": "29.02"},
  "jp_sales": {"N": "3.77"},
  "release_date": {"S": "19-11-2006"}
}'''
    add_code_block(doc, json_sample)

    # Section 3
    doc.add_heading('3. Application Logic: Queries and Insights', level=1)
    doc.add_paragraph(
        "To satisfy the need of a single query per group member we have used a pair of very intricate financial and time based analytical queries."
    )
    
    # 3.2
    doc.add_heading('3.1 Complex Query 1: Regional Market Strategy Analysis', level=2)
    doc.add_paragraph(
        "Purpose: To consolidate international and regional incomes of gigantic genre divisions. This is done to ascertain "
        "the geographic markets that generate the highest revenue in certain types of games thus guiding the marketing "
        "stakeholders on regional budget areas."
    )
    doc.add_paragraph("Code Implementation:")
    code2 = get_code_snippet("src/query_regional_strategy.py", "def query_regional_strategy", lines_count=13)
    add_code_block(doc, code2)
    
    doc.add_paragraph(
        "Findings & Discussion: The query unveiled gigantic, unnoticeable differences in regional expenditure. Indicatively, "
        "in the case of Sports genre, a record breaking 1.18 Billion units have been sold worldwide. Nevertheless, it was "
        "not North America, but Europe (PAL) that was the major market, propelled by FIFA blockbusters dominating the top 5 lists. "
        "On the other hand, the Action genre (that also brought in enormous revenue of 1.12 Billion units) is completely dominated "
        "by the North American market, in part because of the Western-centric nature of such franchises as Grand Theft Auto. "
        "This observation tells business attorneys a very valuable lesson: it turns out that the one-size-fits-all global release "
        "strategy is not economically sound. The developers are required to geo-target their marketing budgets in terms of genre."
    )
    
    doc.add_paragraph("Below are the visualization results for the Regional Strategy query, showing the sales breakdown for Sports and Action genres:")
    add_image_with_caption(doc, "visualizations/regional_strategy_Sports.png", "Regional Sales Breakdown: Sports Genre")
    doc.add_paragraph(
        "The nature of the Sports genre is that it has a very high concentration of sales in PAL and North American regions as "
        "indicated in the figure above. The bar charts easily reveal that even though Sports games are popular globally, the "
        "highest density of revenues is located in regions where FIFA and the major sports leagues in North America have the "
        "largest licensing and fan base."
    )
    add_image_with_caption(doc, "visualizations/regional_strategy_Action.png", "Regional Sales Breakdown: Action Genre")
    doc.add_paragraph(
        "Conversely, the Action genre chart is significantly more biased towards North America. The imbalance between NA-based "
        "sales and sales in other parts of the world indicates that action titles that were developed in the West (such as "
        "Grand Theft Auto or Call of Duty) are the backbone of the economic performance of the genre. This visualization "
        "affirms a marketing emphasis on the US and Canada is the most ROI marketing choice of Action titles."
    )

    # 3.3
    doc.add_heading('3.2 Complex Query 2: Temporal Platform Lifecycle Analysis', level=2)
    doc.add_paragraph(
        "Purpose: To compare yearly sales volume of software with average scores of critics on a yearly basis. This query aligns "
        "the specific boom and bust cycles of gaming hardware to ascertain the connection amid software attachment rates and hardware age."
    )
    doc.add_paragraph("Code Implementation:")
    code3 = get_code_snippet("src/query_platform_lifecycle.py", "def query_platform_lifecycle", lines_count=13)
    add_code_block(doc, code3)
    
    doc.add_paragraph(
        "Findings & Discussion: The mined time series data was able to map the precise lifecycles of famous consoles. The "
        "PlayStation 2 (PS2) exhibited a sustained growth curve that reached a high of 176.94M units of software sold in 2002 "
        "and also had commendably high critics scores throughout its multi-year peak. Conversely, Nintendo Wii saw an astronomical "
        "high (107.39M units in 2009) followed by a sudden and drastic drop in sales and quality of the games (the shovelware effect). "
        "This demonstrates that strong initial sales of hardware do not translate into a stable ecosystem in the long term in case "
        "the quality of software becomes worse. The PS2 shows how software quality over nine years is the vehicle needed to propel "
        "a hardware life cycle."
    )
    
    doc.add_paragraph("The following charts illustrate the software lifecycle and quality trends for the PS2 and Wii platforms:")
    add_image_with_caption(doc, "visualizations/platforms/lifecycle_PS2.png", "Platform Lifecycle: PlayStation 2")
    doc.add_paragraph(
        "PS2 chart (above) demonstrates a typical, normal lifecycle. Note that the software sales (blue bars) tend to develop "
        "very high in the initial 3 years and plateau in the high. More importantly, even when the site became a mass-market "
        "success, the red line (average critic rating) remains high, suggesting it retained a high threshold to quality."
    )
    add_image_with_caption(doc, "visualizations/platforms/lifecycle_Wii.png", "Platform Lifecycle: Nintendo Wii")
    doc.add_paragraph(
        "The Wii chart narrates the other story. Although the sales volume shot up more than the PS2 during the years when it "
        "was in its lean, the downturn is much sharper. Based on the visualization, the software sales disintegrated in 2010, "
        "when the trend of casual gaming became a saturation. It represents an actual thousand-foot fall of the edge, and is "
        "a visual warning to the developers of the riskiness of trend-based hardware adoption."
    )

    # Section 4
    doc.add_heading('4. Source Code Overview', level=1)
    doc.add_paragraph(
        "The entire code to load the data, create indices, query, and generate insights was written in Python with the Boto3 AWS SDK. "
        "The project submission includes the codebase that is fully commented and located in the src/ directory."
    )
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("setup_db.py: ").bold = True
    p.add_run("The strict Boto3 schema definitions are contained in this file, which will provision all the 2 GSIs and the Base Table.")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("verify_load.py: ").bold = True
    p.add_run("The ETL (Extract, Transform, Load) logic that provides the cleansing of the 63,000+ rows CSV, normalization of the dates, and the nulls processing, and the highly-threaded batch loading into the DynamoDB Local.")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("query_simple_lookup.py: ").bold = True
    p.add_run("It runs the simple Point-Read lookups.")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("query_regional_strategy.py: ").bold = True
    p.add_run("Runs the complex partition iteration and financial aggregation of the Regional Strategy insight.")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("query_platform_lifecycle.py: ").bold = True
    p.add_run("Runs the temporal analysis, automated batch processing, and matplotlib visualization generation of the Lifecycle insight.")

    # Section 5
    doc.add_heading('5. Conclusion', level=1)
    doc.add_paragraph(
        "After successfully migrating a very complicated, 63,791-row historical dataset into DynamoDB, we designed a very scaled "
        "and powerful analytics engine. We were enabled to entirely circumvent the technical constraints and linear time complexities "
        "of flat-file analysis through the strategic deployment of specific Global Secondary Indexes. The ensuing questions offered "
        "testable, data-supported intelligence on both the regional marketing approaches and hardware ecosystem lifecycles. This "
        "project shows that properly designed NoSQL design is an extremely powerful instrument to perform large scale exploratory "
        "data analysis and a meaningful business insight, when structured using the right design."
    )

    output_name = 'Project_Report_Final_V5.docx'
    doc.save(output_name)
    print(f"Successfully updated and generated {output_name}")

if __name__ == '__main__':
    create_report()
