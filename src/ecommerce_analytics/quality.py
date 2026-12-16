
from __future__ import annotations

import pandas as pd

from .transform import FACT_COLUMNS


def build_quality_report(tables: dict[str, pd.DataFrame]) -> dict:
    fact = tables["fact_order_items"]

    # One row per order for order-level checks.
    orders = fact.drop_duplicates("order_id")

    delivered_orders = orders[
        orders["is_delivered"].eq(1)
    ]

    return {
        "fact_order_items_rows": int(len(fact)),
        "distinct_orders": int(fact["order_id"].nunique()),
        "duplicate_order_item_keys": int(
            fact.duplicated(
                ["order_id", "order_item_id"]
            ).sum()
        ),
        "missing_product_id": int(fact["product_id"].isna().sum()),
        "missing_customer_id": int(fact["customer_id"].isna().sum()),
        "missing_customer_unique_id": int(
            fact["customer_unique_id"].isna().sum()
        ),
        "negative_price_rows": int((fact["price"] < 0).sum()),
        "missing_purchase_timestamp": int(
            fact["order_purchase_timestamp"].isna().sum()
        ),
        "delivered_orders_without_delivery_date": int(
            delivered_orders[
                "order_delivered_customer_date"
            ].isna().sum()
        ),
    }


def validate_model(tables: dict[str, pd.DataFrame]) -> None:
    fact = tables["fact_order_items"]

    missing = set(FACT_COLUMNS) - set(fact.columns)
    extra = set(fact.columns) - set(FACT_COLUMNS)

    if missing:
        raise ValueError(
            f"Fact table missing columns: {sorted(missing)}"
        )

    if extra:
        raise ValueError(
            f"Unexpected fact table columns: {sorted(extra)}"
        )

    if fact.duplicated(
        ["order_id", "order_item_id"]
    ).any():
        raise ValueError(
            "Duplicate order_id/order_item_id keys found in fact table"
        )

    if (fact["price"].dropna() < 0).any():
        raise ValueError("Negative item price found")

    if (fact["freight_value"].dropna() < 0).any():
        raise ValueError("Negative freight value found")

    if not fact["is_delivered"].isin([0, 1]).all():
        raise ValueError("Invalid is_delivered values found")

    if not fact["is_late"].dropna().isin([0, 1]).all():
        raise ValueError("Invalid is_late values found")
