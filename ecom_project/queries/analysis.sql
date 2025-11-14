WITH customer_metrics AS (
    SELECT
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(p.amount) AS total_spent
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN payments p ON p.order_id = o.order_id
    GROUP BY c.customer_id
),
product_rank AS (
    SELECT
        c.customer_id,
        pr.name AS product_name,
        SUM(oi.quantity) AS total_quantity,
        ROW_NUMBER() OVER (
            PARTITION BY c.customer_id
            ORDER BY SUM(oi.quantity) DESC, pr.name
        ) AS product_rank
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products pr ON pr.product_id = oi.product_id
    GROUP BY c.customer_id, pr.product_id
)
SELECT
    cm.customer_name,
    cm.total_orders,
    ROUND(cm.total_spent, 2) AS total_amount_spent,
    pr.product_name AS top_product
FROM customer_metrics cm
LEFT JOIN product_rank pr
    ON cm.customer_id = pr.customer_id
    AND pr.product_rank = 1
ORDER BY cm.total_spent DESC;

