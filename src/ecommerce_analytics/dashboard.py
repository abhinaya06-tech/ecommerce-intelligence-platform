
from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "ecommerce_analytics.db"

st.set_page_config(
    page_title="E-commerce Intelligence",
    page_icon="📊",
    layout="wide",
)

st.title("E-commerce Intelligence Platform")
st.caption(
    "Marketplace performance | Olist public dataset | "
    "Data analytics portfolio project"
)

if not DB_PATH.exists():
    st.error(f"SQLite database not found: {DB_PATH}")
    st.stop()


# --------------------------------------------------
# 2. LOAD DATA FROM SQLITE
# --------------------------------------------------

@st.cache_data(show_spinner="Loading analytics database...")
def load_data(db_path: str, modified_time: float) -> pd.DataFrame:
    with sqlite3.connect(db_path) as connection:
        df = pd.read_sql_query(
            "SELECT * FROM fact_order_items",
            connection,
        )

    required_columns = {
        "order_id",
        "order_item_id",
        "customer_unique_id",
        "order_status",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "customer_state",
        "category",
        "price",
        "freight_value",
        "review_score",
        "is_delivered",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Database is missing columns: {sorted(missing)}"
        )

    date_columns = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
        )

    numeric_columns = [
        "price",
        "freight_value",
        "review_score",
        "is_delivered",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df["is_delivered"] = (
        df["is_delivered"].fillna(0).eq(1)
    )

    df["category"] = df["category"].fillna("Unknown")
    df["customer_state"] = df["customer_state"].fillna("Unknown")

    return df


try:
    df = load_data(
        str(DB_PATH),
        DB_PATH.stat().st_mtime,
    )
except Exception as error:
    st.error(f"Unable to load the SQLite database: {error}")
    st.stop()

if df.empty:
    st.warning("The fact_order_items table is empty.")
    st.stop()

st.caption(
    f"Data source: SQLite | {len(df):,} order-item records"
)


# --------------------------------------------------
# 3. SIDEBAR FILTERS
# --------------------------------------------------

with st.sidebar:
    st.header("Dashboard Filters")

    min_date = df["order_purchase_timestamp"].dropna().min()
    max_date = df["order_purchase_timestamp"].dropna().max()

    date_range = None

    if pd.notna(min_date) and pd.notna(max_date):
        date_range = st.date_input(
            "Purchase date range",
            value=(min_date.date(), max_date.date()),
            min_value=min_date.date(),
            max_value=max_date.date(),
        )

    states = sorted(df["customer_state"].unique().tolist())

    selected_states = st.multiselect(
        "Customer state",
        states,
    )

    categories = sorted(df["category"].unique().tolist())

    selected_categories = st.multiselect(
        "Product category",
        categories,
    )


# --------------------------------------------------
# 4. APPLY FILTERS
# --------------------------------------------------

filtered = df.copy()

if date_range:
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range

        filtered = filtered[
            filtered["order_purchase_timestamp"].dt.date.between(
                start_date,
                end_date,
            )
        ]

    elif isinstance(date_range, date):
        filtered = filtered[
            filtered["order_purchase_timestamp"].dt.date == date_range
        ]

if selected_states:
    filtered = filtered[
        filtered["customer_state"].isin(selected_states)
    ]

if selected_categories:
    filtered = filtered[
        filtered["category"].isin(selected_categories)
    ]

delivered = filtered[
    filtered["is_delivered"]
].copy()

# One row per order for order-level calculations.
orders = delivered.drop_duplicates("order_id").copy()


# --------------------------------------------------
# 5. KPI CALCULATIONS
# --------------------------------------------------

gmv = delivered["price"].fillna(0).sum()

freight = delivered["freight_value"].fillna(0).sum()

order_count = orders["order_id"].nunique()

aov = gmv / order_count if order_count else 0

avg_review = orders["review_score"].mean()

# Exclude orders without both delivery dates.
valid_dates = orders.dropna(
    subset=[
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
).copy()

valid_dates["is_late_calculated"] = (
    valid_dates["order_delivered_customer_date"]
    > valid_dates["order_estimated_delivery_date"]
)

late_rate = (
    valid_dates["is_late_calculated"].mean() * 100
    if not valid_dates.empty
    else 0
)

# Identify repeat buyers using customer_unique_id.
customer_counts = (
    orders.dropna(subset=["customer_unique_id"])
    .groupby("customer_unique_id")["order_id"]
    .nunique()
)

repeat_customers = int((customer_counts > 1).sum())
known_customers = len(customer_counts)

repeat_rate = (
    repeat_customers / known_customers * 100
    if known_customers
    else 0
)


# --------------------------------------------------
# 6. KPI DISPLAY
# --------------------------------------------------

st.subheader("Business Overview")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Delivered GMV", f"R$ {gmv:,.2f}")
c2.metric("Delivered Orders", f"{order_count:,}")
c3.metric("Average Order Value", f"R$ {aov:,.2f}")
c4.metric("Late Delivery Rate", f"{late_rate:.2f}%")

c5.metric(
    "Average Review",
    f"{avg_review:.2f}" if pd.notna(avg_review) else "N/A",
)

c6, c7, _ = st.columns(3)

c6.metric("Total Freight", f"R$ {freight:,.2f}")
c7.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")

st.divider()


# --------------------------------------------------
# 7. MONTHLY GMV TREND
# --------------------------------------------------

st.subheader("Sales Performance")

left, right = st.columns(2)

with left:
    monthly = delivered.dropna(
        subset=["order_purchase_timestamp"]
    ).copy()

    monthly["month"] = (
        monthly["order_purchase_timestamp"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly = monthly.groupby(
        "month",
        as_index=False,
    ).agg(
        gmv=("price", "sum"),
        orders=("order_id", "nunique"),
    )

    if not monthly.empty:
        fig = px.line(
            monthly,
            x="month",
            y="gmv",
            markers=True,
            title="Monthly Delivered GMV",
            labels={
                "month": "Purchase Month",
                "gmv": "GMV (R$)",
            },
        )

        fig.update_layout(height=380)
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No monthly sales data for these filters.")


# --------------------------------------------------
# 8. TOP PRODUCT CATEGORIES
# --------------------------------------------------

with right:
    cat = delivered.groupby(
        "category",
        as_index=False,
    ).agg(
        gmv=("price", "sum"),
        orders=("order_id", "nunique"),
    )

    cat = cat.nlargest(12, "gmv").sort_values("gmv")

    if not cat.empty:
        cat["category_label"] = (
            cat["category"]
            .str.replace("_", " ", regex=False)
            .str.title()
        )

        fig = px.bar(
            cat,
            x="gmv",
            y="category_label",
            orientation="h",
            title="Top 12 Product Categories by GMV",
            labels={
                "gmv": "GMV (R$)",
                "category_label": "Category",
            },
        )

        fig.update_layout(height=380)
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No category data for these filters.")


# --------------------------------------------------
# 9. CUSTOMER AND MARKET ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("Customer and Market Analysis")

left, right = st.columns(2)

with left:
    state = delivered.groupby(
        "customer_state",
        as_index=False,
    ).agg(
        gmv=("price", "sum"),
        orders=("order_id", "nunique"),
    )

    state = state.nlargest(12, "gmv")

    if not state.empty:
        fig = px.bar(
            state,
            x="customer_state",
            y="gmv",
            title="Top States by Delivered GMV",
            labels={
                "customer_state": "Customer State",
                "gmv": "GMV (R$)",
            },
        )

        fig.update_layout(height=380)
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No state data for these filters.")


with right:
    reviews = orders.dropna(
        subset=["review_score"]
    )

    if not reviews.empty:
        review_distribution = (
            reviews["review_score"]
            .value_counts()
            .sort_index()
            .rename_axis("score")
            .reset_index(name="orders")
        )

        fig = px.bar(
            review_distribution,
            x="score",
            y="orders",
            title="Customer Review Score Distribution",
            labels={
                "score": "Review Score",
                "orders": "Orders",
            },
        )

        fig.update_layout(height=380)
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No review data for these filters.")


# --------------------------------------------------
# 10. DELIVERY PERFORMANCE BY STATE
# --------------------------------------------------

st.divider()
st.subheader("Delivery and Customer Experience")

left, right = st.columns(2)

with left:
    if not valid_dates.empty:
        delivery_state = valid_dates.groupby(
            "customer_state",
            as_index=False,
        ).agg(
            orders=("order_id", "nunique"),
            late_rate=("is_late_calculated", "mean"),
        )

        delivery_state["late_rate"] *= 100

        delivery_state = delivery_state.nlargest(
            12,
            "late_rate",
        ).sort_values("late_rate")

        fig = px.bar(
            delivery_state,
            x="late_rate",
            y="customer_state",
            orientation="h",
            title="Highest Late-Delivery Rates by State",
            labels={
                "late_rate": "Late Delivery Rate (%)",
                "customer_state": "Customer State",
            },
        )

        fig.update_layout(height=380)
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No valid delivery dates for these filters.")


# --------------------------------------------------
# 11. REVIEW SCORE VS DELIVERY PERFORMANCE
# --------------------------------------------------

with right:
    review_delivery = valid_dates.dropna(
        subset=["review_score"]
    ).copy()

    if not review_delivery.empty:
        review_delivery["delivery_group"] = (
            review_delivery["is_late_calculated"]
            .map({
                True: "Late",
                False: "On time / early",
            })
        )

        review_comparison = review_delivery.groupby(
            "delivery_group",
            as_index=False,
        ).agg(
            average_review=("review_score", "mean"),
            orders=("order_id", "nunique"),
        )

        review_comparison["average_review"] = (
            review_comparison["average_review"].round(2)
        )

        fig = px.bar(
            review_comparison,
            x="delivery_group",
            y="average_review",
            text="average_review",
            title="Review Scores vs Delivery Performance",
            labels={
                "delivery_group": "Delivery Group",
                "average_review": "Average Review (out of 5)",
            },
        )

        fig.update_traces(
            texttemplate="%{text:.2f}",
            textposition="inside",
        )

        fig.update_layout(
            height=380,
            yaxis_range=[0, 5],
        )

        st.plotly_chart(fig, width="stretch")
    else:
        st.info("No review and delivery data for these filters.")


# --------------------------------------------------
# 12. CUSTOMER RETENTION ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("Customer Retention Analysis")

if not customer_counts.empty:
    customer_segments = pd.DataFrame([
        {
            "customer_type": "One-time",
            "customers": int((customer_counts == 1).sum()),
            "orders": int(customer_counts[customer_counts == 1].sum()),
        },
        {
            "customer_type": "Repeat",
            "customers": int((customer_counts > 1).sum()),
            "orders": int(customer_counts[customer_counts > 1].sum()),
        },
    ])

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            customer_segments,
            x="customer_type",
            y="customers",
            text="customers",
            title="One-time vs Repeat Customers",
            labels={
                "customer_type": "Customer Type",
                "customers": "Unique Customers",
            },
        )

        fig.update_layout(height=350)
        st.plotly_chart(fig, width="stretch")

    with right:
        fig = px.bar(
            customer_segments,
            x="customer_type",
            y="orders",
            text="orders",
            title="Delivered Orders by Customer Type",
            labels={
                "customer_type": "Customer Type",
                "orders": "Delivered Orders",
            },
        )

        fig.update_layout(height=350)
        st.plotly_chart(fig, width="stretch")

else:
    st.info("No customer identifier data for these filters.")


# --------------------------------------------------
# 13. FREIGHT BURDEN BY CATEGORY
# --------------------------------------------------

st.divider()
st.subheader("Logistics Cost Analysis")

freight_data = delivered.groupby(
    "category",
    as_index=False,
).agg(
    item_value=("price", "sum"),
    freight=("freight_value", "sum"),
)

freight_data = freight_data[
    freight_data["item_value"] > 0
].copy()

if not freight_data.empty:
    freight_data["freight_pct"] = (
        freight_data["freight"]
        / freight_data["item_value"]
        * 100
    )

    freight_data = freight_data.nlargest(
        12,
        "freight_pct",
    ).sort_values("freight_pct")

    freight_data["category_label"] = (
        freight_data["category"]
        .str.replace("_", " ", regex=False)
        .str.title()
    )

    fig = px.bar(
        freight_data,
        x="freight_pct",
        y="category_label",
        orientation="h",
        title="Highest Freight-to-Item-Value Ratios",
        labels={
            "freight_pct": "Freight / Item Value (%)",
            "category_label": "Category",
        },
    )

    fig.update_layout(height=450)
    st.plotly_chart(fig, width="stretch")
else:
    st.info("No freight data for these filters.")


# --------------------------------------------------
# 14. DETAILED CATEGORY PERFORMANCE
# --------------------------------------------------

st.divider()
st.subheader("Detailed Category Performance")

if not delivered.empty:
    category_summary = delivered.groupby(
        "category",
        as_index=False,
    ).agg(
        gmv=("price", "sum"),
        freight=("freight_value", "sum"),
        orders=("order_id", "nunique"),
        units=("order_item_id", "count"),
    )

    # Average review at order-category grain.
    category_reviews = (
        delivered.drop_duplicates(
            ["order_id", "category"]
        )
        .groupby(
            "category",
            as_index=False,
        )
        .agg(
            average_review=("review_score", "mean")
        )
    )

    category_summary = category_summary.merge(
        category_reviews,
        on="category",
        how="left",
        validate="one_to_one",
    )

    category_summary["freight_to_item_value_pct"] = (
        category_summary["freight"]
        / category_summary["gmv"].replace(0, pd.NA)
        * 100
    )

    category_summary = category_summary.sort_values(
        "gmv",
        ascending=False,
    )

    st.dataframe(
        category_summary.round(2),
        width="stretch",
        hide_index=True,
    )

    st.download_button(
        "Download filtered category analysis",
        category_summary.to_csv(index=False),
        "category_analysis.csv",
        "text/csv",
    )

else:
    st.info("No delivered orders match the selected filters.")


# --------------------------------------------------
# 15. PROJECT NOTES
# --------------------------------------------------

st.divider()

st.caption(
    "Data source: Olist Brazilian E-Commerce Public Dataset. "
    "GMV represents delivered item sales value, not profit. "
    "Late delivery rate excludes orders without valid delivery dates. "
    "Order-level measures are calculated after deduplicating order items. "
    "Repeat buyers are identified using customer_unique_id."
)
