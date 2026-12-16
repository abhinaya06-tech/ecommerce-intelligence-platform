# Data dictionary (analytics model)

## fact_order_items
One row per order item (`order_id`, `order_item_id`).

| Column | Meaning |
|---|---|
| order_id | Order identifier |
| order_item_id | Item sequence within an order |
| product_id | Product identifier |
| seller_id | Seller identifier |
| price | Item price |
| freight_value | Freight allocated to item |
| customer_id | Customer identifier |
| order_status | Marketplace order status |
| order_purchase_timestamp | Order purchase timestamp |
| order_delivered_customer_date | Actual delivery timestamp |
| order_estimated_delivery_date | Estimated delivery timestamp |
| customer_state | Customer state |
| review_score | Mean order review score |
| category | English category where translation exists |
| item_total | Item price plus freight |
| delivery_days | Purchase-to-delivery elapsed days |
| is_late | True when actual delivery is after estimate |
| is_delivered | True when status is delivered |

## Important modelling cautions
- `payment_value` and `review_score` are order-level values repeated across item rows after joining. Deduplicate by order before aggregating them.
- `customer_unique_id` represents a customer across orders; `customer_id` is an order-specific customer record in the Olist schema. The project currently reports repeat-customer rate using `customer_id` as a conservative order-level key. For a more accurate returning-customer analysis, extend the fact model to include `customer_unique_id` from the customer table and use it in customer-level metrics.
- A missing review is not a zero review.
- Missing delivery dates should not be treated as on-time deliveries.
