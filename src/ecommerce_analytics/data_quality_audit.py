
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

datasets = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv"
}

def audit_dataset(name, filename):

    print("\n" + "=" * 65)
    print("DATA QUALITY AUDIT:", name.upper())
    print("=" * 65)

    df = pd.read_csv(DATA_PATH / filename)

    # 1. Basic information
    print("\n1. BASIC INFORMATION")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    # 2. Missing values
    print("\n2. MISSING VALUES")
    missing = df.isnull().sum()
    missing_percent = (missing / len(df)) * 100

    missing_report = pd.DataFrame({
        "Missing Count": missing,
        "Missing Percentage": missing_percent.round(2)
    })

    print(missing_report[missing_report["Missing Count"] > 0])

    # 3. Duplicate records
    print("\n3. DUPLICATE RECORDS")
    print("Completely duplicated rows:", df.duplicated().sum())

    # 4. Data types
    print("\n4. DATA TYPES")
    print(df.dtypes)

    # 5. Numerical analysis
    print("\n5. NUMERICAL SUMMARY")
    print(df.describe().to_string())

    return df


# Run audit for every dataset
all_data = {}

for name, filename in datasets.items():
    all_data[name] = audit_dataset(name, filename)

# Additional business-specific checks
print("\n" + "=" * 65)
print("BUSINESS VALIDATION CHECKS")
print("=" * 65)

items = all_data["order_items"]
reviews = all_data["reviews"]
payments = all_data["payments"]

print("\nNegative product prices:",
      (items["price"] < 0).sum())

print("Negative freight values:",
      (items["freight_value"] < 0).sum())

print("Invalid review scores:",
      (~reviews["review_score"].between(1, 5)).sum())

print("Non-positive payment values:",
      (payments["payment_value"] <= 0).sum())

print("\nAUDIT COMPLETED!")

print("\n" + "=" * 60)
print("PRIMARY KEY VALIDATION")
print("=" * 60)

key_checks = {
    "orders": ("orders", ["order_id"]),
    "customers": ("customers", ["customer_id"]),
    "products": ("products", ["product_id"]),
    "sellers": ("sellers", ["seller_id"]),
    "order_items": ("order_items", ["order_id", "order_item_id"]),
    "payments": ("payments", ["order_id", "payment_sequential"]),
    "reviews": ("reviews", ["review_id"])
}

for name, (dataset, columns) in key_checks.items():

    df = all_data[dataset]

    duplicates = df.duplicated(subset=columns).sum()

    print(f"\n{name.upper()}")
    print("Key columns:", columns)
    print("Duplicate keys:", duplicates)

    if duplicates == 0:
        print("Status: PASS")
    else:
        print("Status: INVESTIGATE")
print("\nPRIMARY KEY VALIDATION COMPLETED!")

# INVESTIGATE DUPLICATE REVIEW IDs

print("\n" + "=" * 60)
print("REVIEW ID DUPLICATE INVESTIGATION")
print("=" * 60)

reviews = all_data["reviews"]

duplicate_reviews = reviews[
    reviews.duplicated(subset=["review_id"], keep=False)
].sort_values("review_id")

print("Rows involved in duplicate review IDs:", len(duplicate_reviews))
print("\nFirst 20 duplicate records:")
print(duplicate_reviews.head(20).to_string(index=False))

print("\nNumber of unique duplicated review IDs:")
print(duplicate_reviews["review_id"].nunique())

# CHECK WHETHER DUPLICATE REVIEW IDs HAVE IDENTICAL CONTENT

review_content_columns = [
    "review_score",
    "review_comment_title",
    "review_comment_message",
    "review_creation_date",
    "review_answer_timestamp"
]

review_comparison = (
    duplicate_reviews
    .groupby("review_id")[review_content_columns]
    .nunique(dropna=False)
)

identical_content = (
    review_comparison
    .eq(1)
    .all(axis=1)
)

print("\nDUPLICATE REVIEW CONTENT CHECK")
print("Repeated review IDs:", len(review_comparison))
print("IDs with identical content:", identical_content.sum())
print("IDs with different content:", (~identical_content).sum())

# CHECK REVIEWS PER ORDER

print("\n" + "=" * 60)
print("REVIEW RECORDS PER ORDER")
print("=" * 60)

reviews_per_order = reviews.groupby("order_id").size()

print("Total review records:", len(reviews))
print("Unique orders with reviews:", reviews["order_id"].nunique())
print("Orders with multiple reviews:", (reviews_per_order > 1).sum())
print("Maximum reviews for one order:", reviews_per_order.max())

print("\nOrders with multiple reviews:")
print(reviews_per_order[reviews_per_order > 1].head(10))
