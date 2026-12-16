
from __future__ import annotations

import pandas as pd

from .cleaning import (
    clean_orders,
    clean_items,
    clean_reviews,
    summarize_reviews_by_order,
)

FACT_COLUMNS = [
    "order_id",
    "order_item_id",
    "product_id",
    "seller_id",
    "price",
    "freight_value",
    "customer_id",
    "customer_unique_id",
    "order_status",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "customer_city",
    "customer_state",
    "review_score",
    "category",
    "is_late",
    "is_delivered",
]


def build_model(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:

    # 1. Clean the main tables.
    orders = clean_orders(tables["orders"])
    items = clean_items(tables["items"])
    reviews = clean_reviews(tables["reviews"])

    customers = tables["customers"].drop_duplicates(
        subset=["customer_id"]
    ).copy()

    products = tables["products"].drop_duplicates(
        subset=["product_id"]
    ).copy()

    sellers = tables["sellers"].drop_duplicates(
        subset=["seller_id"]
    ).copy()

    # 2. Translate product categories into English.
    if "category_translation" in tables:
        translations = tables["category_translation"].drop_duplicates(
            subset=["product_category_name"]
        )

        products = products.merge(
            translations,
            on="product_category_name",
            how="left",
            validate="many_to_one",
        )

        products["category"] = (
            products["product_category_name_english"]
            .fillna(products["product_category_name"])
            .fillna("unknown")
        )
    else:
        products["category"] = (
            products["product_category_name"].fillna("unknown")
        )

    # 3. Aggregate reviews to one row per order.
    # This prevents multiple reviews from duplicating order items.
    review_summary = summarize_reviews_by_order(reviews)

    # 4. Attach customer information to orders.
    customer_info = customers[
        [
            "customer_id",
            "customer_unique_id",
            "customer_city",
            "customer_state",
        ]
    ]

    orders = orders.merge(
        customer_info,
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    # 5. Attach the order-level review summary.
    orders = orders.merge(
        review_summary,
        on="order_id",
        how="left",
        validate="one_to_one",
    )

    # 6. Join order details to order items.
    # Each join must preserve one row per order item.
    order_columns = [
        "order_id",
        "customer_id",
        "customer_unique_id",
        "order_status",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "customer_city",
        "customer_state",
        "review_score",
    ]

    fact = items.merge(
        orders[order_columns],
        on="order_id",
        how="left",
        validate="many_to_one",
    )

    # 7. Attach product category.
    fact = fact.merge(
        products[["product_id", "category"]],
        on="product_id",
        how="left",
        validate="many_to_one",
    )

    fact["category"] = fact["category"].fillna("unknown")

    # 8. Delivery flags.
    # Use 1/0 integers for SQLite compatibility.
    fact["is_delivered"] = (
        fact["order_status"].eq("delivered").astype("int64")
    )

    # Keep missing delivery dates as NULL, not as "on time".
    valid_dates = (
        fact["order_delivered_customer_date"].notna()
        & fact["order_estimated_delivery_date"].notna()
    )

    fact["is_late"] = pd.Series(
        pd.NA,
        index=fact.index,
        dtype="Int64",
    )

    fact.loc[valid_dates, "is_late"] = (
        fact.loc[valid_dates, "order_delivered_customer_date"]
        > fact.loc[valid_dates, "order_estimated_delivery_date"]
    ).astype("int64")

    # 9. Keep exactly the columns in the SQLite fact table.
    missing_columns = set(FACT_COLUMNS) - set(fact.columns)

    if missing_columns:
        raise ValueError(
            f"Fact table is missing columns: {sorted(missing_columns)}"
        )

    fact = fact[FACT_COLUMNS].copy()

    # 10. Return the fact table and supporting dimensions.
    return {
        "fact_order_items": fact,
        "dim_orders": orders,
        "dim_customers": customers,
        "dim_products": products,
        "dim_sellers": sellers,
    }
