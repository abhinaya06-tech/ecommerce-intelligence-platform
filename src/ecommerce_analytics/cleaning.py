
from __future__ import annotations

import pandas as pd


DATE_COLUMNS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


def parse_dates(
    df: pd.DataFrame,
    columns: list[str]
) -> pd.DataFrame:
    df = df.copy()

    for col in columns:
        if col in df.columns:
            df[col] = pd.to_datetime(
                df[col],
                errors="coerce"
            )

    return df


def clean_orders(orders: pd.DataFrame) -> pd.DataFrame:
    orders = parse_dates(orders, DATE_COLUMNS)

    if orders["order_id"].duplicated().any():
        raise ValueError("Duplicate order_id values found.")

    return orders


def clean_items(items: pd.DataFrame) -> pd.DataFrame:
    items = items.copy()

    if items.duplicated(
        subset=["order_id", "order_item_id"]
    ).any():
        raise ValueError("Duplicate order item keys found.")

    for col in ["price", "freight_value"]:
        items[col] = pd.to_numeric(
            items[col],
            errors="coerce"
        )

    items = items.dropna(
        subset=["price", "freight_value"]
    )

    items = items[
        (items["price"] >= 0) &
        (items["freight_value"] >= 0)
    ]

    return items


def clean_reviews(reviews: pd.DataFrame) -> pd.DataFrame:
    reviews = reviews.copy()

    reviews["review_score"] = pd.to_numeric(
        reviews["review_score"],
        errors="coerce"
    )

    reviews = reviews[
        reviews["review_score"].between(1, 5) |
        reviews["review_score"].isna()
    ]

    return reviews


def summarize_reviews_by_order(
    reviews: pd.DataFrame
) -> pd.DataFrame:

    return reviews.groupby(
        "order_id",
        as_index=False
    ).agg(
        review_score=("review_score", "mean"),
        review_count=("review_id", "size"),
    )



def clean_payments(
    payments: pd.DataFrame
) -> pd.DataFrame:

    payments = payments.copy()

    payments["payment_value"] = pd.to_numeric(
        payments["payment_value"],
        errors="coerce"
    )

    payments["payment_installments"] = pd.to_numeric(
        payments["payment_installments"],
        errors="coerce"
    )

    payments["invalid_payment_value"] = (
        payments["payment_value"].isna() |
        (payments["payment_value"] <= 0)
    )

    return payments
