
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from ecommerce_analytics.cleaning import (
    clean_orders,
    clean_items,
    clean_reviews,
    clean_payments,
    summarize_reviews_by_order,
)

DATA = Path("data/raw")

orders = pd.read_csv(DATA / "olist_orders_dataset.csv")
items = pd.read_csv(DATA / "olist_order_items_dataset.csv")
reviews = pd.read_csv(DATA / "olist_order_reviews_dataset.csv")
payments = pd.read_csv(DATA / "olist_order_payments_dataset.csv")

cleaned_orders = clean_orders(orders)
cleaned_items = clean_items(items)
cleaned_reviews = clean_reviews(reviews)
cleaned_payments = clean_payments(payments)

review_summary = summarize_reviews_by_order(cleaned_reviews)

print("\nCLEANING RESULTS")
print("-------------------------")

print("Orders before:", len(orders))
print("Orders after:", len(cleaned_orders))

print("Items before:", len(items))
print("Items after:", len(cleaned_items))

print("Reviews before:", len(reviews))
print("Reviews after:", len(cleaned_reviews))

print("Payments before:", len(payments))
print("Payments after:", len(cleaned_payments))

print("Orders with review summaries:", len(review_summary))

print("\nORDER DATE TYPES")
print(cleaned_orders[
    ["order_purchase_timestamp", "order_delivered_customer_date"]
].dtypes)

print("\nINVALID PAYMENTS")
print(cleaned_payments["invalid_payment_value"].sum())

print("\nCLEANING TEST COMPLETED!")
