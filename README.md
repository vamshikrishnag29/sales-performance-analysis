# Sales Performance Analysis (SQL + Python)

An analysis of three years of order data. It answers four business questions: How are sales trending? Which products and regions make money? Where are we losing money? How dependent are we on a few customers?

> **Practice project.** The 10,211 order lines are made up by a script (`generate_data.py`, fixed seed). The findings below are true for this sample data. Some patterns were built into the data on purpose.

## Questions and answers

### 1. How are sales trending?
Sales were $4.19M in 2023, $4.37M in 2024 (+4.4%) and $5.09M in 2025 (+16.3%). November and December together bring 22.7% of yearly sales (an even spread would be 16.7%), so stock and staff planning should focus on Q4.

![Monthly sales](charts/01_monthly_sales.png)

### 2. Which categories make the money?
Controllers are 45% of sales ($6.1M) but have the lowest margin (21.0%). Cables have the highest margin (42.5%) but are small. Total margin is 28.9%.

![Category](charts/02_category.png)

### 3. Which regions perform best?
West is the biggest region ($5.8M, 43% of sales). South has the lowest margin (26.5%) and the highest average discount (14.1% against about 10% elsewhere).

![Region](charts/03_region.png)

### 4. Where do we lose money?
Margin falls steadily as the discount grows: 37.7% with no discount, 14.6% at 21 to 30%, and **-8.5% above 30%**. All 313 order lines that lose money are Controllers sold at 35 to 40% discount. Together they lose $58,038. The same product at 30% discount or less earns a 24.7% margin.

![Discount and margin](charts/04_discount_margin.png)

### 5. How dependent are we on a few customers?
The top 10 customers (of 400) make 32% of sales. The top 20% make 67%. It takes 148 customers (37%) to reach 80% of sales, so this business is less concentrated than the classic 80/20 rule.

![Pareto](charts/05_pareto.png)

## Recommendations (based on this data)

1. **Set a discount floor for Controllers.** Do not approve over 30% without a manager. This removes the only loss-making lines.
2. **Look at South discounts.** They are about 4 points higher on average and the region has the lowest margin.
3. **Plan Q4 early.** Stock and staff for November and December.
4. **Protect the top 10 customers.** They are about one third of sales.

## How it was built

| File | What it does |
|---|---|
| `generate_data.py` | Makes `data/orders.csv` |
| `sql/queries.sql` | 9 queries: monthly trend, year over year (LAG), category, region, discount bands, loss lines, Pareto (running total window function), best months (RANK) |
| `analysis.py` | Loads the CSV into SQLite, runs the queries, checks the SQL totals against pandas, draws the charts, saves result tables in `results/` |

```
pip install pandas matplotlib
python generate_data.py
python analysis.py
```

The script stops with an error if the SQL totals and the pandas totals do not match.

## Skills shown

SQL (aggregation, CASE, CTE, window functions LAG, RANK and running totals), pandas, matplotlib, turning numbers into findings and recommendations, and checking one calculation against another.
