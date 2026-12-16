# E-commerce Intelligence Platform
**Portfolio-grade, end-to-end data analytics project using the real Olist Brazilian E-commerce public dataset.**

This repository is designed to demonstrate a data analyst workflow:
- ingest and validate multiple relational CSV tables;
- clean and transform raw order, customer, product, seller, payment and review data;
- build an analytics-ready order-line fact table and supporting dimensions;
- run business-focused SQL analysis;
- explore KPIs and trends in an interactive Streamlit dashboard;
- produce reproducible outputs and automated data-quality checks.

> **Data note:** The Olist dataset is not bundled in this ZIP. Download it from Kaggle (link below) and place the CSV files in `data/raw/`. The dataset contains real anonymised marketplace records; it is not fabricated portfolio data.

## 1. Business questions

1. How are revenue, orders, average order value and freight costs changing over time?
2. Which product categories and sellers contribute most to marketplace GMV?
3. What proportion of orders are delivered late, and how does lateness relate to review scores?
4. Which customer states and cities contribute most to demand?
5. How concentrated is revenue among repeat customers?
6. Which payment methods and instalment patterns are most common?
7. Where are the largest operational opportunities?

**Important metric definition:** This project uses *GMV* (gross merchandise value) as the sum of item prices for delivered orders. It is not accounting revenue or profit. Olist's public data does not provide complete cost-of-goods, marketing, refund and operating-cost information, so profit and customer lifetime value are not claimed.

## 2. Dataset

Download: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Extract the CSV files into `data/raw/`. Expected core files:

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `product_category_name_translation.csv`

The project can run without the translation file; untranslated category names will remain available.

## 3. Project architecture

```text
Raw Kaggle CSVs
      |
      v
Validation + cleaning (Python / pandas)
      |
      v
Analytics-ready tables (CSV in data/processed)
      |
      +----> SQL analysis (SQLite locally; SQL scripts portable to MySQL with minor syntax changes)
      |
      +----> Streamlit interactive dashboard
      |
      +----> Quality checks + exported KPI report
```

## 4. Setup in VS Code

Requires Python 3.10 or newer.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Put the Kaggle CSV files in `data/raw/`, then run:

```powershell
python -m ecommerce_analytics.pipeline
```

Run the dashboard:
```powershell
streamlit run src/ecommerce_analytics/dashboard.py
```

Run tests:
```powershell
$env:PYTHONPATH="src"
pytest -q
```

### Optional: use Kaggle API

Configure your Kaggle API credentials as described by Kaggle, then:
```powershell
pip install kaggle
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip
```

## 5. Outputs

After the pipeline succeeds:
- `data/processed/fact_order_items.csv`
- `data/processed/dim_customers.csv`
- `data/processed/dim_products.csv`
- `data/processed/dim_sellers.csv`
- `data/processed/dim_orders.csv`
- `data/processed/data_quality_report.json`
- `reports/executive_kpis.json`
- `reports/monthly_performance.csv`
- `reports/category_performance.csv`
- `reports/state_performance.csv`

## 6. Analytics definitions

| KPI | Definition |
|---|---|
| Delivered orders | Distinct orders with status `delivered` |
| GMV | Sum of item price for delivered orders |
| Freight value | Sum of freight value for delivered orders |
| AOV | GMV / delivered orders |
| Late delivery rate | Delivered orders delivered after estimated delivery date / delivered orders with both dates |
| Average review score | Mean review score attached to an order |
| Repeat customer rate | Customers with more than one delivered order / customers with at least one delivered order |
| On-time delivery rate | Delivered orders delivered on or before estimated date / delivered orders with both dates |

## 7. Suggested portfolio presentation

Do not merely upload screenshots. Explain:
- the business problem and stakeholder;
- the grain of the fact table (one row per order item);
- how you handled missing timestamps and unmatched category translations;
- why GMV is not profit;
- at least three findings supported by the output data;
- two recommendations and the limitations of the dataset.

Never invent findings. Run the pipeline and use the generated reports to write your actual findings.

## 8. Next improvements

- Load transformed tables into MySQL and create indexes.
- Build a Power BI report using `fact_order_items.csv` and dimensions.
- Add cohort retention and RFM segmentation.
- Add scheduled refresh and a data dictionary.
- Deploy the Streamlit dashboard.

## License / attribution

Dataset ownership and terms remain with the dataset publisher. Review the Kaggle dataset page before redistribution. This repository's code is provided as a learning portfolio template.
