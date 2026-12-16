import pandas as pd
from ecommerce_analytics.metrics import calculate_kpis

def sample_fact():
    return pd.DataFrame({
        "order_id": ["o1", "o1", "o2"],
        "order_item_id": [1, 2, 1],
        "order_status": ["delivered", "delivered", "delivered"],
        "price": [100.0, 50.0, 200.0],
        "freight_value": [10.0, 5.0, 20.0],
        "customer_id": ["c1", "c1", "c1"],
        "customer_state": ["SP", "SP", "SP"],
        "review_score": [5.0, 5.0, 4.0],
        "order_delivered_customer_date": pd.to_datetime(["2020-01-05", "2020-01-05", "2020-01-08"]),
        "order_estimated_delivery_date": pd.to_datetime(["2020-01-06", "2020-01-06", "2020-01-07"]),
        "payment_value": [165.0, 165.0, 220.0],
    })

def test_kpis_use_order_grain_for_order_count_and_repeat_customers():
    result = calculate_kpis(sample_fact())
    assert result["delivered_orders"] == 2
    assert result["gmv"] == 350.0
    assert result["average_order_value"] == 175.0
    assert result["late_delivery_rate_pct"] == 50.0
    assert result["repeat_customer_rate_pct"] == 100.0
