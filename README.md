# Global Sales Performance & Profitability Dashboard

An interactive sales dashboard (HTML/JavaScript) that tracks global sales and profitability across regions, products and customer segments.

# Live Dashboard
https://claude.ai/artifact/LhZNXLLzGbawjw1n1ea3gp

# Dataset
500 sample orders (2023-2025): Order_ID, Order_Date, Region, Country, Product_Category, Product_Name, Sales, Profit, Quantity, Discount, Customer_Segment.

| File | Purpose |
|---|---|
| Global_Sales_Raw.csv | Raw data (511 rows with duplicates and blanks) |
| Global_Sales_Clean.csv / .xlsx | Cleaned data (500 rows) |
| sales_dashboard_prep.py | Python script: data generation, cleaning, KPI check |
| Global_Sales_Dashboard.html | Interactive dashboard |
| Global_Sales_Dashboard_Project_Report.docx | Full project report |
| Dashboard_Layout_Preview.png, Scatter_Sales_vs_Profit.png | Chart previews |

# KPI formulas
- Profit Margin % = SUM(Profit) / SUM(Sales)
- Sales Growth % (YoY) = (Sales this year - Sales last year) / Sales last year
- Average Order Value = SUM(Sales) / number of orders
- Adjusted Profit = Profit - (Discount_Adjustment x Sales), with the adjustment from 0% to 20%

# Dashboard features
- KPI cards: Total Sales, Total Profit, Profit Margin %, Average Order Value
- Charts: sales by region, sales by country (coloured by margin), category contribution, monthly trend, sales vs profit by segment
- Filters: Year, Region, Product Category, Customer Segment
- Click a region bar to filter the other charts
- Discount slider to simulate profit

# Key findings
- Total sales $529.6K, profit $89.4K, margin 16.9%, AOV $1,059
- Technology gives 65% of sales; Office Supplies has the best margin (27.9%)
- Margin falls from 20.1% with no discount to 6.9% at a 20% discount

# Run the Python script
pip install pandas numpy matplotlib openpyxl
python sales_dashboard_prep.py

# Tools
HTML, JavaScript, Python (pandas, matplotlib), Excel/CSV
