-- Q1. Which categories bring the most sales, and what share of the total?
SELECT
    d.item_type,
    ROUND(SUM(f.total_sales), 2) AS total_sales,
    ROUND(100.0 * SUM(f.total_sales) / SUM(SUM(f.total_sales)) OVER (), 2) AS pct_of_total
FROM fact_sales f
JOIN dim_product d ON f.product_key = d.product_key
GROUP BY d.item_type
ORDER BY total_sales DESC;


-- Q2. Top 3 suppliers in each category
WITH  supplier_sales AS (
	SELECT 
		d.supplier,
		d.item_type,
		SUM(f.total_sales) AS total_sales,
		RANK() OVER (PARTITION BY d.item_type ORDER BY SUM(f.total_sales) DESC ) AS rnk
	FROM  fact_sales f
	INNER JOIN  dim_product d
		ON f.product_key = d.product_key
	WHERE d.supplier != 'NO SUPPLIER' AND d.item_type NOT IN ('DUNNAGE', 'REF')
	GROUP BY  d.supplier, d.item_type
)
SELECT * 
FROM supplier_sales
WHERE rnk <= 3
ORDER BY  item_type;



-- Q3. Quarter-over-quarter growth per category
SELECT
    item_type,
    quarter,
    total_sales,
    LAG(total_sales) OVER (PARTITION BY item_type ORDER BY quarter) AS prev_quarter,
    ROUND(100.0 * (total_sales - LAG(total_sales) OVER (PARTITION BY item_type ORDER BY quarter)) 
    	/ NULLIF(LAG(total_sales) OVER (PARTITION BY item_type ORDER BY quarter), 0), 2) AS growth_pct
FROM sales_summary_by_category
ORDER BY item_type, quarter;
