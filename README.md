# Reporting Server
A high-performance Python-based reporting engine designed to handle massive datasets. It transforms SQL queries into professional PDF, Excel, and CSV documents with advanced caching and memory management.

## 🚀 Performance Benchmarks
Tested with large datasets to ensure enterprise-grade stability:

#### 80,000+ Rows: Generated as PDF in ~90 seconds (approx. 6,500+ pages).

#### 80,000+ Rows: Generated as CSV in ~2.8 seconds.

#### 80,000+ Rows: Generated as Excel in ~40 seconds.

Data Handling: Optimized with pandas, ReportLab, and manual Garbage Collection (gc) to prevent memory leaks during large exports.

## 🛠 Installation & Setup
####  Option 1: Local Installation
Clone the repository:

```
git clone https://github.com/Talhadeveloperr/Reporting-Server
cd reporting-server
```
Install dependencies:

```
pip install -r requirements.txt
```
Run the server:

```
python run.py
```
#### Option 2: Docker Setup
```
cd reporting-server
docker compose build
docker compose up
```
## 🏗 Project Structure & Workflow
To create a new report, follow this standardized flow:

####  SQL Query: Save your .sql file in the app/queries/ folder.

#### Report Logic: Create a class in app/reports/ (e.g., fee_challan_report.py) inheriting from BaseReport.

Use load_sql() to fetch your query.

Handle data cleaning/renaming using pandas.

Implement fetch_sql with the built-in caching mechanism.

#### Routes: Define the API endpoints in app/routes/.

#### Services: Use the specialized utility services:

#### PDFService: For complex PDF layouts (uses ReportLab and tempfile).

#### ExcelService & CSVService: Optimized pandas writers.

#### LedgerService: Specifically for high-density academic/financial ledgers.

## 📝 Implementation Example (Reference)
1. Creating the Report Class
Your report class should handle the data lifecycle. It uses a cache system to avoid redundant database hits for the same parameters.



## Reference: app/reports/fee_challan_report.py
```
class FeeChallanReport(BaseReport):
    def fetch_sql(self, from_date, to_date):
        # 1. Check Cache
        # 2. Load SQL from /queries/fee_challan.sql
        # 3. Execute via database connection
        # 4. Return Dataframe 
```        
2. Defining the API Route
Routes serve the generated files and ensure system cleanup after the download is complete.


## Reference: app/routes/report_routes.py
```
@report_bp.route("/api/fee_challan/pdf")
def fee_challan_pdf():
    # 1. Fetch data from Report Class
    # 2. Generate file via PDFService (returns temp path)
    # 3. Return flask_send_file
    # 4. Cleanup: Delete temp file and clear cache on close
```    
## 📈 Monitoring & Logging
The system includes a dynamic logging utility in app/utils/logger.py. It tracks three specific areas:

App Logger: General system health.

Request Logger: API hits and user activity.

Performance Logger: Detailed breakdown of SQL execution time, Pandas processing time, and Rendering time.

### Sample Performance Log:
```
INFO | performance | Report: FeeChallanReport | SQL: 1.6788s | Pandas: 0.2102s | TOTAL: 2.9324s | Rows: 80853
```

🔗 Accessing the Service
Once the server is running, you can access the reporting interface or API endpoints:
```
Base URL: http://localhost:3000

Fee Challan Report: http://localhost:3000/report/fee_challan
```