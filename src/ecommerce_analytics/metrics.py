
from __future__ import annotations

import pandas as pd


def order_level(fact: pd.DataFrame) -> pd.DataFrame:
    required = ["order_id", "order_status"]

    missing = set(required) - set(fact.columns)
    if missing:
        raise ValueError(
            f"Missing required order columns: {sorted(missing)}"
        )

    optional = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "customer_id",
        "customer_unique_id",
        "customer_state",
        "review_score",
    ]

    cols = required + [
        col for col in optional if col in fact.columns
    ]

    return fact[cols].drop_duplicates("order_id").copy()


def calculate_kpis(fact: pd.DataFrame) -> dict:
    orders = order_level(fact)

    delivered = orders[
        orders["order_status"].eq("delivered")
    ]

    delivered_ids = set(delivered["order_id"])

    delivered_items = fact[
        fact["order_id"].isin(delivered_ids)
    ]

    gmv = float(
        delivered_items["price"].fillna(0).sum()
    )

    order_count = int(
        delivered["order_id"].nunique()
    )

    valid_dates = delivered[
        delivered["order_delivered_customer_date"].notna()
        & delivered["order_estimated_delivery_date"].notna()
    ]

    late = (
        valid_dates["order_delivered_customer_date"]
        > valid_dates["order_estimated_delivery_date"]
    )

    # Use the actual buyer identifier when available.
    # customer_id is only a fallback for smaller test datasets.
    customer_column = (
        "customer_unique_id"
        if "customer_unique_id" in delivered.columns
        else "customer_id"
    )

    if customer_column in delivered.columns:
        known_customers = delivered.dropna(
            subset=[customer_column]
        )

        customer_counts = known_customers.groupby(
            customer_column
        )["order_id"].nunique()

        repeat_rate = (
            float((customer_counts > 1).mean() * 100)
            if len(customer_counts)
            else 0.0
        )
    else:
        repeat_rate = 0.0

    average_review = delivered["review_score"].mean()

    return {
        "delivered_orders": order_count,
        "gmv": round(gmv, 2),
        "average_order_value": (
            round(gmv / order_count, 2)
            if order_count
            else 0.0
        ),
        "freight_value": round(
            float(
                delivered_items["freight_value"].fillna(0).sum()
            ),
            2,
        ),
        "late_delivery_rate_pct": (
            round(float(late.mean() * 100), 2)
            if len(late)
            else 0.0
        ),
        "average_review_score": (
            round(float(average_review), 2)
            if pd.notna(average_review)
            else None
        ),
        "repeat_customer_rate_pct": round(
            repeat_rate, 2
        ),
    }


def monthly_performance(fact: pd.DataFrame) -> pd.DataFrame:
    delivered = fact[
        fact["is_delivered"].eq(1)
    ].copy()

    delivered = delivered.dropna(
        subset=["order_purchase_timestamp"]
    )

    out = delivered.groupby(
        delivered["order_purchase_timestamp"].dt.to_period("M")
    ).agg(
        gmv=("price", "sum"),
        freight=("freight_value", "sum"),
        order_count=("order_id", "nunique"),
        item_count=("order_item_id", "count"),
    ).reset_index()

    out["month"] = out["order_purchase_timestamp"].astype(str)

    out["aov"] = (
        out["gmv"] / out["order_count"].replace(0, pd.NA)
    )

    return out.drop(
        columns=["order_purchase_timestamp"]
    )


def category_performance(fact: pd.DataFrame) -> pd.DataFrame:
    delivered = fact[
        fact["is_delivered"].eq(1)
    ].copy()

    return delivered.groupby(
        "category",
        dropna=False,
    ).agg(
        gmv=("price", "sum"),
        orders=("order_id", "nunique"),
        units=("order_item_id", "count"),
        avg_review=("review_score", "mean"),
    ).reset_index().sort_values(
        "gmv",
        ascending=False,
    )


def state_performance(fact: pd.DataFrame) -> pd.DataFrame:
    delivered = fact[
        fact["is_delivered"].eq(1)
    ].copy()

    return delivered.groupby(
        "customer_state",
        dropna=False,
    ).agg(
        gmv=("price", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"),
        avg_review=("review_score", "mean"),
    ).reset_index().sort_values(
        "gmv",
        ascending=False,
    )
