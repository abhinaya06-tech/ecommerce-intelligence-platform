# Interview guide: explain this project confidently

## 90-second project explanation

"I built an end-to-end e-commerce analytics platform using the public Olist marketplace dataset. The raw source contains separate tables for orders, order items, customers, products, sellers, payments and reviews. I used Python and pandas to validate and clean those tables, then created an analytics-ready order-item fact table with supporting dimensions. I analysed GMV, average order value, category performance, customer repeat behaviour, delivery performance and review scores. I wrote SQL queries for business questions and built an interactive Streamlit dashboard with date, state and category filters. One important modelling decision was preserving the fact table's grain at one row per order item and deduplicating order-level measures before calculating order counts. I also documented limitations: GMV is not profit, and public data does not include all cost information."

## Questions you must be able to answer

1. What is the grain of your fact table?
2. Why can summing payment_value across item rows overstate payment totals?
3. What is the difference between GMV, revenue and profit?
4. Why did you aggregate reviews to order level?
5. How did you handle missing delivery dates?
6. What is a primary key? What is a composite key?
7. Why use a left join instead of an inner join during enrichment?
8. What business decision could be made from late-delivery analysis?
9. What are the limitations of this dataset?
10. How would you optimise the pipeline for a larger dataset?

## Critical warning

Do not claim an insight until you have run the pipeline and checked the actual output. Never claim profit, churn, causation or customer lifetime value from fields that do not support those measures.
