-- SQLite-friendly analytics schema. Import the processed CSVs into tables with matching names.
-- Fact grain: one row per (order_id, order_item_id).
CREATE TABLE IF NOT EXISTS fact_order_items (
    order_id TEXT NOT NULL,
    order_item_id INTEGER NOT NULL,
    product_id TEXT,
    seller_id TEXT,
    price REAL,
    freight_value REAL,
    customer_id TEXT,
    customer_unique_id TEXT,
    order_status TEXT,
    order_purchase_timestamp TEXT,
    order_delivered_customer_date TEXT,
    order_estimated_delivery_date TEXT,
    customer_city TEXT,
    customer_state TEXT,
    review_score REAL,
    category TEXT,
    is_late INTEGER,
    is_delivered INTEGER,
    PRIMARY KEY (order_id, order_item_id)
);
CREATE INDEX IF NOT EXISTS idx_fact_purchase_date ON fact_order_items(order_purchase_timestamp);
CREATE INDEX IF NOT EXISTS idx_fact_category ON fact_order_items(category);
CREATE INDEX IF NOT EXISTS idx_fact_customer ON fact_order_items(customer_id);
CREATE INDEX IF NOT EXISTS idx_fact_state ON fact_order_items(customer_state);
CREATE INDEX IF NOT EXISTS idx_fact_unique_customer
ON fact_order_items(customer_unique_id);