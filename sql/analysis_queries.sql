-- name: kpi_summary
SELECT COUNT(*) AS orders, COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(sales)) AS total_sales, ROUND(SUM(profit)) AS total_profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS margin_pct,
       ROUND(AVG(sales)) AS avg_order_value
FROM sales;

-- name: monthly_growth
WITH m AS (SELECT strftime('%Y-%m', order_date) AS month, SUM(sales) AS sales FROM sales GROUP BY 1)
SELECT month, ROUND(sales) AS sales,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY month)) / LAG(sales) OVER (ORDER BY month), 1) AS mom_growth_pct,
       ROUND(SUM(sales) OVER (PARTITION BY substr(month,1,4) ORDER BY month)) AS ytd_sales
FROM m ORDER BY month;

-- name: top_products_per_category
WITH p AS (SELECT category, product, SUM(sales) AS sales FROM sales GROUP BY 1,2),
r AS (SELECT *, RANK() OVER (PARTITION BY category ORDER BY sales DESC) AS rnk FROM p)
SELECT category, product, ROUND(sales) AS sales, rnk FROM r WHERE rnk <= 2 ORDER BY category, rnk;

-- name: region_performance
SELECT region, COUNT(*) AS orders, ROUND(SUM(sales)) AS sales,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM sales GROUP BY region ORDER BY sales DESC;

-- name: discount_impact
SELECT discount, COUNT(*) AS orders, ROUND(SUM(profit)) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM sales GROUP BY discount ORDER BY discount;

-- name: top_customers
SELECT customer_id, COUNT(*) AS orders, ROUND(SUM(sales)) AS lifetime_sales
FROM sales GROUP BY customer_id ORDER BY lifetime_sales DESC LIMIT 10;
