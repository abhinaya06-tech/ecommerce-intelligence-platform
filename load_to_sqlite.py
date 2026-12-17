
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "ecommerce_analytics.db"
CSV_PATH = BASE_DIR / "data" / "processed" / "fact_order_items.csv"
SCHEMA_PATH = BASE_DIR / "sql" / "01_schema.sql"

TABLE_NAME = "fact_order_items"
EXPECTED_ROWS = 112650
BATCH_SIZE = 5000

EXPECTED_COLUMNS = [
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


def convert_value(column, value):
    if value == "":
        return None

    if column in ("order_item_id", "is_late", "is_delivered"):
        return int(value)

    if column in ("price", "freight_value", "review_score"):
        return float(value)

    return value


def main():
    # Check required input files
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")

    # Create the database and table automatically if they do not exist
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(
            SCHEMA_PATH.read_text(encoding="utf-8")
        )

    placeholders = ", ".join(["?"] * len(EXPECTED_COLUMNS))

    column_names = ", ".join(
        f'"{column}"' for column in EXPECTED_COLUMNS
    )

    insert_sql = (
        f'INSERT INTO "{TABLE_NAME}" '
        f"({column_names}) VALUES ({placeholders})"
    )

    inserted = 0

    # Import processed CSV data into SQLite
    with sqlite3.connect(DB_PATH) as conn:

        db_columns = [
            row[1]
            for row in conn.execute(
                f'PRAGMA table_info("{TABLE_NAME}")'
            )
        ]

        if db_columns != EXPECTED_COLUMNS:
            raise ValueError(
                f"Database columns do not match.\n"
                f"Expected: {EXPECTED_COLUMNS}\n"
                f"Found: {db_columns}"
            )

        current_count = conn.execute(
            f'SELECT COUNT(*) FROM "{TABLE_NAME}"'
        ).fetchone()[0]

        if current_count != 0:
            raise ValueError(
                f"The table already contains {current_count} rows. "
                "Import stopped to prevent duplicate data."
            )

        conn.execute("BEGIN")

        with open(
            CSV_PATH,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if reader.fieldnames != EXPECTED_COLUMNS:
                raise ValueError(
                    "CSV columns do not match the expected schema."
                )

            batch = []

            for row in reader:
                values = tuple(
                    convert_value(column, row[column])
                    for column in EXPECTED_COLUMNS
                )

                batch.append(values)

                if len(batch) >= BATCH_SIZE:
                    conn.executemany(insert_sql, batch)
                    inserted += len(batch)
                    batch.clear()

            if batch:
                conn.executemany(insert_sql, batch)
                inserted += len(batch)

        # Validate imported data
        actual_count = conn.execute(
            f'SELECT COUNT(*) FROM "{TABLE_NAME}"'
        ).fetchone()[0]

        duplicate_count = conn.execute(
            f'''
            SELECT COUNT(*)
            FROM (
                SELECT order_id, order_item_id
                FROM "{TABLE_NAME}"
                GROUP BY order_id, order_item_id
                HAVING COUNT(*) > 1
            )
            '''
        ).fetchone()[0]

        if inserted != EXPECTED_ROWS:
            raise ValueError(
                f"Expected {EXPECTED_ROWS} CSV rows, found {inserted}."
            )

        if actual_count != EXPECTED_ROWS:
            raise ValueError(
                f"Expected {EXPECTED_ROWS} database rows, "
                f"found {actual_count}."
            )

        if duplicate_count != 0:
            raise ValueError(
                f"Found {duplicate_count} duplicate order-item keys."
            )

    print("Database import completed successfully.")
    print(f"Rows imported: {inserted}")
    print(f"Rows in SQLite: {actual_count}")
    print(f"Duplicate order-item keys: {duplicate_count}")
    print(f"Database: {DB_PATH}")


if __name__ == "__main__":
    main()
