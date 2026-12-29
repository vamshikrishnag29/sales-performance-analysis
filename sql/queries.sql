-- Queries used in the analysis. Table: orders (one row per order line). Works on SQLite, SQL Server and Snowflake
-- with small changes (date functions differ).

-- Q1. Sales, profit and margin by month
-- name: monthly
SELECT substr(order_date, 1, 7)                    AS year_month,
       ROUND(SUM(sales), 2)                        AS sales,
       ROUND(SUM(profit), 2)                       AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2)  AS margin_pct,
       COUNT(*)                                    AS order_lines
FROM orders
GROUP BY 1
ORDER BY 1;

-- Q2. Year over year growth
-- name: yearly
SELECT year,
       sales,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY year)) / LAG(sales) OVER (ORDER BY year), 1) AS growth_pct,
       profit,
       ROUND(100.0 * profit / sales, 2) AS margin_pct
FROM (SELECT CAST(substr(order_date, 1, 4) AS INTEGER) AS year,
             ROUND(SUM(sales), 2) AS sales,
             ROUND(SUM(profit), 2) AS profit
      FROM orders GROUP BY 1)
ORDER BY year;

-- Q3. Category performance
-- name: category
SELECT category,
       ROUND(SUM(sales), 2)                        AS sales,
       ROUND(SUM(profit), 2)                       AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2)  AS margin_pct,
       ROUND(AVG(discount) * 100, 1)               AS avg_discount_pct
FROM orders
GROUP BY category
ORDER BY sales DESC;

-- Q4. Region performance
-- name: region
SELECT region,
       ROUND(SUM(sales), 2)                        AS sales,
       ROUND(SUM(profit), 2)                       AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2)  AS margin_pct,
       ROUND(AVG(discount) * 100, 1)               AS avg_discount_pct
FROM orders
GROUP BY region
ORDER BY sales DESC;

-- Q5. Margin by discount band
-- name: discount_band
SELECT CASE WHEN discount = 0    THEN '0: none'
            WHEN discount <= 0.10 THEN '1: up to 10%'
            WHEN discount <= 0.20 THEN '2: 11 to 20%'
            WHEN discount <= 0.30 THEN '3: 21 to 30%'
            ELSE                       '4: over 30%' END AS discount_band,
       COUNT(*)                                    AS order_lines,
       ROUND(SUM(sales), 2)                        AS sales,
       ROUND(SUM(profit), 2)                       AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2)  AS margin_pct
FROM orders
GROUP BY 1
ORDER BY 1;

-- Q6. Margin by category and discount band (where do we lose money?)
-- name: category_discount
SELECT category,
       CASE WHEN discount > 0.30 THEN 'over 30%' ELSE '30% or less' END AS discount_band,
       COUNT(*)                                    AS order_lines,
       ROUND(SUM(profit), 2)                       AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 2)  AS margin_pct
FROM orders
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q7. Customers ranked by sales, with running share (Pareto)
-- name: pareto
WITH cust AS (
    SELECT customer_id, SUM(sales) AS sales FROM orders GROUP BY customer_id
)
SELECT customer_id,
       ROUND(sales, 2) AS sales,
       ROW_NUMBER() OVER (ORDER BY sales DESC) AS rnk,
       ROUND(100.0 * SUM(sales) OVER (ORDER BY sales DESC ROWS UNBOUNDED PRECEDING) / SUM(sales) OVER (), 2) AS cumulative_pct
FROM cust
ORDER BY sales DESC;

-- Q8. Order lines that lose money, by category
-- name: loss_lines
SELECT category,
       COUNT(*)                         AS lines_with_loss,
       ROUND(SUM(profit), 2)            AS total_loss,
       ROUND(AVG(discount) * 100, 1)    AS avg_discount_pct,
       ROUND(MIN(discount) * 100, 0)    AS min_discount_pct
FROM orders
WHERE profit < 0
GROUP BY category
ORDER BY total_loss;

-- Q9. Best months in each year (window function)
-- name: best_months
SELECT year, year_month, sales
FROM (SELECT substr(order_date, 1, 4) AS year,
             substr(order_date, 1, 7) AS year_month,
             ROUND(SUM(sales), 2) AS sales,
             RANK() OVER (PARTITION BY substr(order_date, 1, 4) ORDER BY SUM(sales) DESC) AS rk
      FROM orders GROUP BY 1, 2)
WHERE rk <= 2
ORDER BY year, rk;
