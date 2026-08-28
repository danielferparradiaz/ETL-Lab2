# Part A - Requirements Traceability

Every dimension, fact measure, KPI and query in this project is justified by at
least one business requirement. The traceability table below drives the design.

## Traceability Table

| Requirement | Analytical Question | Required Data | Expected KPI / Query |
|---|---|---|---|
| **R1** - Monitor monthly net sales trends | What is the net sales trend by month, and where are periods of growth or decline? | `dim_date` (year, month) + `fact_sales.net_sales`, `gross_sales`, `discount_amount`, `quantity` | Monthly net sales trend (net_sales by month), growth/decline per month |
| **R2** - Compare sales performance across stores and channels | How do sales differ by store and by sales channel over time? | `dim_store` (store_name), `dim_channel` (channel_name), optional `dim_date`, + `fact_sales.net_sales`, `quantity` | Sales (net_sales) and units by store and channel, optionally segmented by month |
| **R3** - Identify top-performing product categories and brands | Which categories and brands lead in revenue and units sold? | `dim_product` (category, brand) + `fact_sales.net_sales`, `quantity` | Sales and units by category and brand |
| **R4** - Evaluate promotion performance | How do sales, units and discounts compare across promotion types? | `dim_promotion` (promotion_name, discount_pct) + `fact_sales.net_sales`, `gross_sales`, `discount_amount`, `quantity` | Sales, units and discount amount by promotion |
| **R5** - Analyze gross profit and gross margin | What is the gross profit and gross margin by category, store and month? | `dim_product` (category), `dim_store` (store_name), `dim_date` (month) + `fact_sales.gross_profit`, `net_sales` (margin computed at query time) | Gross profit and gross margin (%) by category, store and month |

## Guiding question
> What information must the Data Warehouse contain in order to answer each
> requirement?

- R1 needs a **Date** dimension (month granularity) and a **Net Sales** measure.
- R2 needs **Store** and **Channel** dimensions (kept as two dimensions because
  store and channel are independent analysis categories).
- R3 needs **Product** dimension attributes **category** and **brand**.
- R4 needs a **Promotion** dimension and the **discount amount** measure.
- R5 needs **category**, **store**, **month** and the measures **gross profit**
  and **net sales** (gross margin derived at query time).

All five requirements share the same **fact**: sales at the sales-line level.

## Design rule applied
The model is driven by the five business requirements, not by the number of
columns available in the source files. For example:
- `transaction_id`, `sale_line_id` and `unit_price_sale` are kept only because
  they define the grain and the net-sales measure.
- Gross margin (%) is **not** stored because it is a derived percentage whose
  aggregation is not straightforward (see Part E guidance); it is calculated in
  queries.
- `dim_store.channel_id` is retained as a descriptive store attribute from the
  reference source, while the fact's channel comes from `dim_channel` to support
  independent channel analysis (R2).
