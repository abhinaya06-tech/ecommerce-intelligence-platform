# E-commerce Intelligence Platform

**An end-to-end e-commerce analytics project using Python, SQL, SQLite, and Streamlit.**

A portfolio project built using the real Olist Brazilian E-Commerce Public Dataset. It demonstrates how raw transactional data can be transformed into analytics-ready datasets, business metrics, SQL insights, and an interactive dashboard.

## Project Overview

This project simulates an e-commerce business intelligence workflow, from raw data ingestion to interactive business reporting.

It demonstrates:

- Data ingestion and validation using Python and pandas.
- Data cleaning and transformation across multiple relational tables.
- Fact and dimension table creation.
- Business analysis using SQL and SQLite.
- Interactive KPI dashboards using Streamlit and Plotly.
- Automated testing and data-quality validation.

## Business Questions

The analysis investigates the following business questions:

1. How are GMV, delivered orders, average order value, and freight costs changing over time?
2. Which product categories and sellers contribute most to marketplace GMV?
3. What percentage of orders are delivered late?
4. How does delivery performance relate to customer review scores?
5. Which customer states contribute most to marketplace demand?
6. How significant are repeat customers?
7. Which operational areas offer opportunities for improvement?

## Dataset

**Source:** [Olist Brazilian E-Commerce Public Dataset – Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The dataset contains anonymised marketplace transaction records from Brazil.

Download and extract the CSV files into `data/raw/`.

Expected files:

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `product_category_name_translation.csv`

The category translation file is optional.

**Note:** The dataset is not included in this repository. Users must download it separately.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and transformation |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| SQL | Business analysis |
| SQLite | Analytical database |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## Project Architecture

```text
             Olist Raw CSV Files
                     |
                     v
           Data Validation & Cleaning
                  (Python)
                     |
                     v
           Data Transformation
                     |
                     v
           Fact & Dimension Tables
                     |
                     v
              SQLite Database
                     |
          +----------+----------+
          |          |          |
          v          v          v
       SQL       KPI Reports  Streamlit
     Analysis                 Dashboard
```

## Repository Structure

```text
ecommerce-intelligence-platform/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── INTERVIEW_GUIDE.md
│   └── PROJECT_PLAN.md
│
├── reports/
│
├── scripts/
│
├── sql/
│   ├── 01_schema.sql
│   └── 02_business_analysis.sql
│
├── src/
│   └── ecommerce_analytics/
│       ├── cleaning.py
│       ├── config.py
│       ├── dashboard.py
│       ├── data_quality_audit.py
│       ├── explore_data.py
│       ├── metrics.py
│       ├── pipeline.py
│       ├── quality.py
│       └── transform.py
│
├── tests/
├── load_to_sqlite.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Requirements

- Python 3.10 or newer
- Git
- Olist dataset downloaded from Kaggle

### 1. Clone the repository

```bash
git clone https://github.com/abhinaya06-tech/ecommerce-intelligence-platform.git
cd ecommerce-intelligence-platform
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pip install -e .
```

### 4. Add the dataset

Download the Kaggle dataset and extract its CSV files into:

```text
data/raw/
```

### 5. Run the data pipeline

```powershell
python -m ecommerce_analytics.pipeline
```

This processes the raw data, generates analytics-ready tables, and produces data-quality and KPI reports.

### 6. Load data into SQLite

```powershell
python load_to_sqlite.py
```

This creates and populates the local SQLite analytics database.

### 7. Launch the dashboard

```powershell
python -m streamlit run src/ecommerce_analytics/dashboard.py
```

Streamlit will provide a local URL to open the interactive dashboard in your browser.

### 8. Run automated tests

```powershell
python -m pytest -q
```
## Dashboard Preview

### Business Overview
![Dashboard Overview](screenshots/dashboard_overview.png)

### Sales and Customer Analysis
![Sales Performance](screenshots/sales_performance.png)

### Delivery and Customer Retention
![Delivery Analysis](screenshots/delivery_analysis.png)

## Dashboard Features

The interactive dashboard provides:

- Business overview and KPI cards.
- Monthly GMV trends.
- Top product category performance.
- Customer demand by state.
- Customer review score distribution.
- Delivery performance by state.
- Relationship between delivery performance and review scores.
- Customer retention analysis.
- Freight cost analysis by category.
- Filterable category performance table with CSV export.

Interactive filters allow users to explore the data by purchase date, customer state, and product category.

## Key Performance Indicators

| KPI | Definition |
|---|---|
| Delivered Orders | Distinct orders with delivered status |
| GMV | Sum of item prices for delivered orders |
| Average Order Value | GMV divided by delivered orders |
| Freight Value | Total freight value for delivered orders |
| Late Delivery Rate | Delivered orders arriving after the estimated date, divided by orders with both dates |
| Average Review Score | Mean customer review score |
| Repeat Customer Rate | Customers with multiple delivered orders divided by customers with at least one delivered order |

**Metric limitation:** GMV is not profit or accounting revenue. The dataset does not provide all costs, refunds, marketing expenses, or operating expenses needed to calculate profitability.

## Generated Outputs

The pipeline generates processed datasets and analytical reports, including:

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

The SQLite database and generated data files are kept locally and are not committed to GitHub.

## Testing and Data Quality

The project includes automated tests covering data cleaning and metric calculations.

Run:

```powershell
python -m pytest -q
```

Data-quality checks also validate important properties of the transformed data, including missing values and duplicate order-item keys.

## Future Improvements

- Build a Power BI reporting layer.
- Add customer cohort analysis and RFM segmentation.
- Improve automated data refresh workflows.
- Deploy the Streamlit dashboard.
- Extend business analysis with additional operational metrics.

## License and Attribution

The dataset is provided by Olist through Kaggle. Review the dataset publisher's terms before redistributing any dataset files.

This repository contains the project's code and documentation for educational and portfolio purposes.
