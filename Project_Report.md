# CSCI 112 Final Project Report: Video Game Sales Analytics using DynamoDB

**Group Members:** Leda, Marino, Wood

---

## Abstract
This project explores a comprehensive Video Game Sales dataset to uncover strategic business insights regarding regional market preferences and hardware platform lifecycles. We chose Amazon DynamoDB as our NoSQL database engine due to its highly performant Global Secondary Indexes (GSIs), which allow us to transform a massive, flat dataset into optimized querying structures. Through a combination of simple and complex queries, we demonstrate how NoSQL partition and sort key designs can be utilized to execute large-scale exploratory data analysis without relying on expensive full-table scans.

---

## 1. Dataset Selection and Description

### 1.1 Description and Structure
The dataset selected for this project is the **Video Game Sales and Rating Dataset** (sourced from reputable repositories such as Kaggle/VGChartz). It contains **63,791 unique records** detailing historical video game sales, critical reception, and release metadata across 40+ years of gaming history.

The dataset is sufficiently large and diverse, capturing various dimensions of the industry:
*   **Identifiers:** `title` (String), `console` (String)
*   **Categorical Data:** `genre` (String), `publisher` (String), `developer` (String)
*   **Temporal Data:** `release_date` (String, formatted DD-MM-YYYY)
*   **Quantitative Metrics:** `critic_score` (Number), `total_sales` (Number), regional sales breakdowns (NA, EU, JP, Other).

**Dataset Link:** [Insert Kaggle/Source Link Here]

### 1.2 Snapshot Sample
Below is a representative snapshot of the dataset schema showing the relevant columns and sample rows:

| title | console | genre | publisher | critic_score | total_sales | release_date |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Grand Theft Auto V | PS3 | Action | Rockstar Games | 9.7 | 20.32 | 17-09-2013 |
| Wii Sports | Wii | Sports | Nintendo | 7.6 | 82.90 | 19-11-2006 |
| Final Fantasy VII | PS | Role-Playing | SquareSoft | 9.2 | 9.72 | 31-01-1997 |

---

## 2. Database Choice and Data Model Design

### 2.1 Database Choice
We selected **Amazon DynamoDB** (running locally via a manual JAR setup for development control) as our NoSQL database system. DynamoDB forces a query-first design mentality, ensuring that our analytics are optimized for read performance at scale.

### 2.2 Data Model Diagram & Structure
Because DynamoDB does not use traditional Entity-Relationship (ER) models with joins, our data model relies on a single-table design heavily augmented by **Global Secondary Indexes (GSIs)** to satisfy distinct access patterns.

**Base Table: `VideoGameSales`**
*   **Partition Key (PK):** `title` (String)
*   **Sort Key (SK):** `console` (String)

**GSI 1: `GenreSalesIndex`** *(Used for Regional Strategy Query)*
*   **PK:** `genre` (String)
*   **SK:** `total_sales` (Number)

**GSI 2: `PlatformTimelineIndex`** *(Used for Platform Lifecycle Query)*
*   **PK:** `console` (String)
*   **SK:** `release_date` (String)

**GSI 3: `ScoreReviewIndex`** *(Used for Quality Analysis / Lookups)*
*   **PK:** `genre` (String)
*   **SK:** `critic_score` (Number)

*(Instruction: You can draw a simple visual box diagram in Google Docs showing the Base Table pointing to the 3 GSIs to satisfy the "diagram" requirement of the rubric.)*

### 2.3 Justification and Sample Document
**Justification:** The composite primary key (`title` + `console`) ensures absolute uniqueness, as games are frequently released across multiple platforms. The GSIs are strictly necessary because querying by `genre` or `console` across 63,000 items would otherwise require a heavily penalized `Scan` operation. By projecting our attributes into GSIs, we enable targeted partition queries (using `Query` operations) that resolve in milliseconds.

**Sample Document (JSON representation in DynamoDB):**
```json
{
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
}
```

---

## 3. Queries and Insights
*To fulfill the requirement of one query per group member, we implemented one simple query and two complex analytical queries.*

### 3.1 Simple Query: Direct Entity Lookup
**Code Section:** `src/query_simple_lookup.py` (Show the `table.get_item(Key={...})` code block).
*   **Purpose:** To retrieve the full analytical profile of a specific game on a specific console instantly using the primary Base Table keys.
*   **Results:** Successfully returned nested developer, publisher, and granular regional sales splits in O(1) time complexity.
*   **Insight / Contribution:** Proves the integrity of the data ingestion pipeline and validates that the highly nested sales data was accurately parsed from the raw CSV into DynamoDB Number types.

### 3.2 Complex Query 1: Regional Market Strategy
**Code Section:** `src/query_regional_strategy.py` (Show the `table.query(IndexName='GenreSalesIndex', ...)` and the Grand Total aggregation logic).
*   **Purpose:** To aggregate global and regional revenue across massive genre partitions to determine which geographic markets drive the most revenue for specific game types.
*   **Results:** The query revealed massive disparities in regional spending. For example, the **Sports** genre generated 1.18 Billion units in sales, with the primary market surprisingly being Europe (PAL), driven heavily by FIFA blockbusters. Conversely, the **Action** genre (1.12 Billion units) is overwhelmingly dominated by the North American market (e.g., Grand Theft Auto). 
*   **Insight / Contribution:** This provides critical business intelligence. It proves that a "global release strategy" is flawed; developers must geo-target their marketing budgets based on genre. Action games require US-centric marketing, while Sports games require European prioritization.

### 3.3 Complex Query 2: Platform Lifecycle Analysis
**Code Section:** `src/query_platform_lifecycle.py` (Show the `table.query(IndexName='PlatformTimelineIndex', ...)` and the `date_str.split('-')[-1]` logic for year extraction).
*   **Purpose:** To cross-reference temporal software sales volume with average critic scores to map the "boom and bust" cycles of gaming hardware.
*   **Results:** The data maps the exact lifecycles of iconic consoles. The **PlayStation 2** demonstrated a perfect, sustained growth curve, peaking at 176.94M software units sold in 2002 while maintaining high critic scores. In contrast, the **Nintendo Wii** had a massive explosive peak (107.39M in 2009) followed by a sharp decline in both sales and quality (shovelware effect).
*   **Insight / Contribution:** Hardware platforms are economic ecosystems. High early sales (like the Wii) do not guarantee long-term ecosystem stability if the software attachment rate and quality decline. The PS2 proves that sustained quality is required for a decade-long hardware lifecycle.

---

## 4. Source Code Structure (Appendix Guide)
*(Instruction: For the Source Code section of your report, provide screenshots or paste the code of these specific files in order)*

All code required for data loading, index creation, querying, and insight generation is included in the `src/` directory.
*   **`setup_db.py`**: Contains the Boto3 schema definitions, Base Table, and all 3 GSI configurations.
*   **`verify_load.py`**: Contains the ETL (Extract, Transform, Load) logic that cleans the CSV data, normalizes dates, and performs the batch loading into DynamoDB Local.
*   **`query_simple_lookup.py`**: Executes the simple Point-Read lookups.
*   **`query_regional_strategy.py`**: Executes the complex partition iteration and financial aggregation for the Regional Strategy insight.
*   **`query_platform_lifecycle.py`**: Executes the temporal analysis, batch processing, and matplotlib visualization generation for the Lifecycle insight.

---

## 5. Conclusion
By migrating this 63,000-row dataset into DynamoDB, we successfully engineered a highly scalable analytics engine. The strategic implementation of the `GenreSalesIndex` and `PlatformTimelineIndex` allowed us to bypass the technical limitations of flat-file analysis. The resulting queries provided provable, data-backed insights into both regional marketing strategies and hardware ecosystem lifecycles, fulfilling the core objectives of this project.
