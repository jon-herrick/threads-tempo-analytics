import pandas as pd
import sqlite3

# Load CSV
df = pd.read_csv("threads_tempo_sales.csv")

# Build in-memory SQLite DB
conn = sqlite3.connect(":memory:")
df.to_sql("sales", conn, index=False, if_exists="replace")

print("=" * 60)
print("THREADS TEMPO — Sales Analysis")
print("=" * 60)

# ── Query A: Revenue and order volume by discount tier ──────────
print("\n── A. Revenue & Volume by Discount Tier ──\n")
query_a = """
SELECT
    discount_pct                            AS discount_tier,
    COUNT(DISTINCT order_id)                AS num_orders,
    SUM(quantity)                           AS total_units,
    ROUND(SUM(revenue), 2)                  AS total_revenue,
    ROUND(AVG(revenue), 2)                  AS avg_order_revenue,
    ROUND(SUM(revenue) / SUM(quantity), 2)  AS revenue_per_unit
FROM sales
GROUP BY discount_pct
ORDER BY discount_pct;
"""
result_a = pd.read_sql(query_a, conn)
print(result_a.to_string(index=False))

# ── Query B: Repeat purchase rate by first-purchase category ────
print("\n\n── B. Repeat Purchase Rate by First-Purchase Category ──\n")
query_b = """
WITH first_orders AS (
    SELECT
        customer_id,
        MIN(date)   AS first_date
    FROM sales
    GROUP BY customer_id
),
first_category AS (
    SELECT
        s.customer_id,
        s.category  AS first_category
    FROM sales s
    JOIN first_orders f
        ON s.customer_id = f.customer_id
        AND s.date = f.first_date
    GROUP BY s.customer_id   -- one row per customer (take first match)
),
order_counts AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS total_orders
    FROM sales
    GROUP BY customer_id
)
SELECT
    fc.first_category,
    COUNT(fc.customer_id)                                               AS total_customers,
    SUM(CASE WHEN oc.total_orders > 1 THEN 1 ELSE 0 END)               AS repeat_buyers,
    ROUND(
        100.0 * SUM(CASE WHEN oc.total_orders > 1 THEN 1 ELSE 0 END)
              / COUNT(fc.customer_id),
        1
    )                                                                   AS repeat_rate_pct
FROM first_category fc
JOIN order_counts oc ON fc.customer_id = oc.customer_id
GROUP BY fc.first_category
ORDER BY repeat_rate_pct DESC;
"""
result_b = pd.read_sql(query_b, conn)
print(result_b.to_string(index=False))

# ── Query C: Top 10 product pairs bought by the same customer ───
print("\n\n── C. Top 10 Product Pairs (Same Customer) ──\n")
query_c = """
WITH customer_products AS (
    SELECT DISTINCT customer_id, product_name
    FROM sales
),
pairs AS (
    SELECT
        a.product_name  AS product_a,
        b.product_name  AS product_b,
        COUNT(*)        AS shared_customers
    FROM customer_products a
    JOIN customer_products b
        ON a.customer_id = b.customer_id
        AND a.product_name < b.product_name   -- avoid dupes and self-pairs
    GROUP BY a.product_name, b.product_name
)
SELECT
    product_a,
    product_b,
    shared_customers
FROM pairs
ORDER BY shared_customers DESC
LIMIT 10;
"""
result_c = pd.read_sql(query_c, conn)
print(result_c.to_string(index=False))

# ── Query D: Accessories cross-purchase rate by primary category ─
print("\n\n── D. Accessories Cross-Purchase Rate by Primary Category ──\n")
query_d = """
WITH customer_spend AS (
    SELECT
        customer_id,
        category,
        SUM(revenue) AS category_spend
    FROM sales
    GROUP BY customer_id, category
),
primary_category AS (
    SELECT
        customer_id,
        category AS primary_category
    FROM customer_spend
    WHERE (customer_id, category_spend) IN (
        SELECT customer_id, MAX(category_spend)
        FROM customer_spend
        GROUP BY customer_id
    )
),
accessories_buyers AS (
    SELECT DISTINCT customer_id
    FROM sales
    WHERE category = 'accessories'
)
SELECT
    pc.primary_category,
    COUNT(DISTINCT pc.customer_id)                                          AS total_customers,
    COUNT(DISTINCT ab.customer_id)                                          AS also_bought_accessories,
    ROUND(
        100.0 * COUNT(DISTINCT ab.customer_id) / COUNT(DISTINCT pc.customer_id),
        1
    )                                                                       AS accessories_pct
FROM primary_category pc
LEFT JOIN accessories_buyers ab ON pc.customer_id = ab.customer_id
GROUP BY pc.primary_category
ORDER BY accessories_pct DESC;
"""
result_d = pd.read_sql(query_d, conn)
print(result_d.to_string(index=False))

conn.close()
print("\n" + "=" * 60)
