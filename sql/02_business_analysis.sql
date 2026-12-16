-- Run after importing data/processed/fact_order_items.csv as fact_order_items.
-- 1. Monthly delivered GMV and order count
SELECT substr(order_purchase_timestamp, 1, 7) AS purchase_month,
       ROUND(SUM(price), 2) AS gmv,
       COUNT(DISTINCT order_id) AS delivered_orders,
       ROUND(SUM(price) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS aov
FROM fact_order_items
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 1;

-- 2. Category contribution
SELECT category,
       ROUND(SUM(price), 2) AS gmv,
       COUNT(DISTINCT order_id) AS orders,
       COUNT(*) AS units,
       ROUND(100.0 * SUM(price) /
         NULLIF((SELECT SUM(price) FROM fact_order_items WHERE order_status='delivered'), 0), 2) AS gmv_share_pct
FROM fact_order_items
WHERE order_status = 'delivered'
GROUP BY category
ORDER BY gmv DESC;

-- 3. Delivery performance by state
SELECT customer_state,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN is_late = 1 THEN order_id END) /
         NULLIF(COUNT(DISTINCT CASE WHEN order_delivered_customer_date IS NOT NULL
                                    AND order_estimated_delivery_date IS NOT NULL THEN order_id END), 0), 2) AS late_rate_pct
FROM fact_order_items
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY late_rate_pct DESC;


-- 4. Review score vs late delivery (order-level analysis)

WITH order_reviews AS (
    SELECT
        order_id,
        MAX(is_late) AS is_late,
        MAX(review_score) AS review_score
    FROM fact_order_items
    WHERE order_status = 'delivered'
    GROUP BY order_id
)

SELECT
    CASE
        WHEN is_late = 1 THEN 'Late'
        ELSE 'On time / early'
    END AS delivery_group,
    ROUND(AVG(review_score), 2) AS average_review,
    COUNT(*) AS orders
FROM order_reviews
WHERE review_score IS NOT NULL
  AND is_late IS NOT NULL
GROUP BY delivery_group;

-- 5. Repeat-customer analysis using customer_unique_id
WITH customer_orders AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS delivered_orders
    FROM fact_order_items
    WHERE order_status = 'delivered'
      AND customer_unique_id IS NOT NULL
    GROUP BY customer_unique_id
)
SELECT
    CASE
        WHEN delivered_orders > 1 THEN 'Repeat'
        ELSE 'One-time'
    END AS customer_type,
    COUNT(*) AS customers,
    SUM(delivered_orders) AS orders
FROM customer_orders
GROUP BY customer_type;

-- 6. Top 10 sellers by delivered GMV
SELECT seller_id, ROUND(SUM(price), 2) AS gmv,
       COUNT(DISTINCT order_id) AS orders
FROM fact_order_items
WHERE order_status = 'delivered'
GROUP BY seller_id
ORDER BY gmv DESC
LIMIT 10;

-- 7. Freight burden by category
SELECT category,
       ROUND(SUM(freight_value), 2) AS freight_total,
       ROUND(SUM(freight_value) / NULLIF(SUM(price), 0) * 100, 2) AS freight_to_item_value_pct
FROM fact_order_items
WHERE order_status = 'delivered'
GROUP BY category
HAVING SUM(price) > 0
ORDER BY freight_to_item_value_pct DESC;

-- 8. Monthly late-delivery trend
-- Orders are grouped by purchase month.
SELECT
    substr(order_purchase_timestamp, 1, 7) AS purchase_month,

    COUNT(DISTINCT order_id) AS delivered_orders,

    COUNT(DISTINCT CASE
        WHEN order_delivered_customer_date IS NOT NULL
         AND order_estimated_delivery_date IS NOT NULL
        THEN order_id
    END) AS orders_with_valid_dates,

    COUNT(DISTINCT CASE
        WHEN is_late = 1 THEN order_id
    END) AS late_orders,

    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN is_late = 1 THEN order_id
        END) /
        NULLIF(COUNT(DISTINCT CASE
            WHEN order_delivered_customer_date IS NOT NULL
             AND order_estimated_delivery_date IS NOT NULL
            THEN order_id
        END), 0),
        2
    ) AS late_delivery_rate_pct

FROM fact_order_items
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 1;