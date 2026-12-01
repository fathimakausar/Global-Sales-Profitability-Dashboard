# Global Sales Performance & Profitability Dashboard

A Tableau dashboard project that tracks global sales and profitability across regions, products and customer segments.

## Live Dashboard
Tableau Public link: *(paste your link here after publishing)*

## Dataset
500 sample orders (2023-2025): Order_ID, Order_Date, Region, Country, Product_Category, Product_Name, Sales, Profit, Quantity, Discount, Customer_Segment.

| File | Purpose |
|---|---|
| Global_Sales_Raw.csv | Raw data (511 rows with duplicates and blanks) |
| Global_Sales_Clean.csv / .xlsx | Cleaned data (500 rows) used in Tableau |
| sales_dashboard_prep.py | Python script: data generation, cleaning, KPI check |
| Dashboard_Layout_Preview.png | Layout preview |

## Calculated fields
- Profit Margin % = `SUM([Profit]) / SUM([Sales])`
- Sales Growth % (YoY) = `(SUM([Sales]) - LOOKUP(SUM([Sales]), -1)) / LOOKUP(SUM([Sales]), -1)`
- Average Order Value = `SUM([Sales]) / COUNTD([Order_ID])`
- Adjusted Profit = `[Profit] - ([Discount_Adjustment] * [Sales])` (parameter 0%-20%)

## Dashboard
KPI cards, sales-by-country map (coloured by margin), sales-by-region bars, category treemap, monthly trend, sales vs profit scatter. Filters: Year, Region, Category, Segment. Filter and highlight actions, plus a discount slider.

## Key findings
- Total sales $529.6K, profit $89.4K, margin 16.9%, AOV $1,059
- Technology = 65% of sales; Office Supplies has the best margin (27.9%)
- Margin falls from 20.1% (no discount) to 6.9% (20% discount)

## Run the Python script
```
pip install pandas numpy matplotlib openpyxl
python sales_dashboard_prep.py
```

## Tools
Tableau Desktop / Public, Python, Excel/CSV
