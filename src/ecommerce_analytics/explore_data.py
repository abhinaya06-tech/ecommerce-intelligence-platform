
import pandas as pd
from pathlib import Path

data_path = Path("data/raw")

files = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv"
]

for filename in files:
    file_path = data_path / filename

    print("\n" + "=" * 50)
    print("DATASET:", filename)

    df = pd.read_csv(file_path)

    print("Total rows:", len(df))
    print("Total columns:", len(df.columns))

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nFirst 5 records:")
    print(df.head())
