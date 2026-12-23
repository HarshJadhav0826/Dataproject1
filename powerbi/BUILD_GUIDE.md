# Building the Power BI dashboard (Power BI Desktop)

1. Load the data with `powerquery.m`, then click **Close & Apply**.
2. Create the `Calendar` table and each measure from `measures.dax`. Format the % measures as percentages.
3. In Model view, drag `Calendar[Date]` to `Sales[order_date]` (one-to-many).
4. Select `Calendar` and choose **Mark as date table** using `Date`. Sort `Month` by `MonthNo`.
5. View > Themes > Browse for themes > `theme.json`.

## Page 1: Overview
- Cards: Total Sales, Total Profit, Profit Margin %, Total Orders, YoY Growth %
- Line chart: X = Month, Legend = Year, Y = Total Sales
- Bar charts: Total Sales by category, and by region
- Slicers: Year, region, category

## Page 2: Products and discounts
- Matrix: category > product, with Total Sales, Total Profit, Profit Margin %
- Column chart: Profit Margin % by discount
- Table: top 10 customers (Top N filter on customer_id by Total Sales)

YoY Growth % is blank for 2024 because there is no 2023 data, so filter the card to 2025.
Save the file as `Retail_Dashboard.pbix` in this folder.
