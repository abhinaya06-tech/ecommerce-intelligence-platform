from __future__ import annotations
import json
import pandas as pd
from .config import RAW_DIR, PROCESSED_DIR, REPORTS_DIR, REQUIRED_FILES
from .transform import build_model
from .quality import build_quality_report, validate_model
from .metrics import calculate_kpis, monthly_performance, category_performance, state_performance

TABLE_FILES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

def load_raw_tables() -> dict[str, pd.DataFrame]:
    missing = [name for name in REQUIRED_FILES if not (RAW_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing required dataset files in data/raw/: " + ", ".join(missing)
            + ". Download and extract the Olist dataset as described in README.md."
        )
    tables = {}
    for key, filename in TABLE_FILES.items():
        path = RAW_DIR / filename
        if path.exists():
            tables[key] = pd.read_csv(path)
    return tables

def run_pipeline() -> dict:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    model = build_model(load_raw_tables())
    validate_model(model)
    for name, df in model.items():
        df.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)
    quality = build_quality_report(model)
    kpis = calculate_kpis(model["fact_order_items"])
    (PROCESSED_DIR / "data_quality_report.json").write_text(json.dumps(quality, indent=2))
    (REPORTS_DIR / "executive_kpis.json").write_text(json.dumps(kpis, indent=2))
    monthly_performance(model["fact_order_items"]).to_csv(REPORTS_DIR / "monthly_performance.csv", index=False)
    category_performance(model["fact_order_items"]).to_csv(REPORTS_DIR / "category_performance.csv", index=False)
    state_performance(model["fact_order_items"]).to_csv(REPORTS_DIR / "state_performance.csv", index=False)
    print("Pipeline completed.")
    print(json.dumps(kpis, indent=2))
    return kpis

if __name__ == "__main__":
    run_pipeline()
