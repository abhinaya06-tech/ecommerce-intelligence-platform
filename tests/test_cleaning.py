
import pandas as pd
import pytest

from ecommerce_analytics.cleaning import (
    clean_orders,
    clean_items,
    clean_reviews,
    clean_payments,
    summarize_reviews_by_order,
)


def test_clean_orders_converts_dates():
    df = pd.DataFrame({
        "order_id": ["A", "B"],
        "order_purchase_timestamp": [
            "2018-01-01",
            "2018-02-01"
        ]
    })

    result = clean_orders(df)

    assert pd.api.types.is_datetime64_any_dtype(
        result["order_purchase_timestamp"]
    )


def test_clean_orders_rejects_duplicate_ids():
    df = pd.DataFrame({
        "order_id": ["A", "A"]
    })

    with pytest.raises(ValueError):
        clean_orders(df)


def test_clean_items_removes_negative_prices():
    df = pd.DataFrame({
        "order_id": ["A", "B"],
        "order_item_id": [1, 1],
        "price": [100, -20],
        "freight_value": [10, 5]
    })

    result = clean_items(df)

    assert len(result) == 1
    assert result.iloc[0]["price"] == 100


def test_clean_reviews_preserves_multiple_reviews():
    df = pd.DataFrame({
        "order_id": ["A", "A"],
        "review_id": ["R1", "R2"],
        "review_score": [4, 2]
    })

    result = clean_reviews(df)

    assert len(result) == 2


def test_summarize_reviews_by_order():
    df = pd.DataFrame({
        "order_id": ["A", "A", "B"],
        "review_id": ["R1", "R2", "R3"],
        "review_score": [4, 2, 5]
    })

    result = summarize_reviews_by_order(df)

    assert len(result) == 2

    order_a = result[result["order_id"] == "A"].iloc[0]

    assert order_a["review_score"] == 3
    assert order_a["review_count"] == 2


def test_clean_payments_flags_invalid_values():
    df = pd.DataFrame({
        "payment_value": [100, 0, -10],
        "payment_installments": [1, 1, 2]
    })

    result = clean_payments(df)

    assert result["invalid_payment_value"].tolist() == [
        False, True, True
    ]
    assert len(result) == 3
