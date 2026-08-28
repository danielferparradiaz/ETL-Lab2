"""Analytical queries mapped to each business requirement.

Each query reads exclusively from the Data Warehouse (not from raw sources),
demonstrating that the dimensional model supports the business needs.

  R1: Monthly net sales trend.
  R2: Sales by store and by channel (optionally segmented by month).
  R3: Sales and units by category and brand.
  R4: Sales, units and discount amount by promotion.
  R5: Gross profit and gross margin by category, store and month.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sqlite3
import pandas as pd

from src.config import DB_PATH

QUERIES = {
    "R1": """
        SELECT
            d.year,
            d.month,
            d.month_name,
            SUM(f.net_sales)                     AS net_sales,
            SUM(f.gross_sales)                   AS gross_sales,
            SUM(f.discount_amount)               AS discount_amount,
            SUM(f.quantity)                      AS units
        FROM fact_sales f
        JOIN dim_date d ON d.date_key = f.date_key
        GROUP BY d.year, d.month, d.month_name
        ORDER BY d.year, d.month;
    """,

    "R2": """
        SELECT
            s.store_name,
            c.channel_name,
            SUM(f.net_sales)     AS net_sales,
            SUM(f.quantity)      AS units
        FROM fact_sales f
        JOIN dim_store s    ON s.store_key = f.store_key
        JOIN dim_channel c  ON c.channel_key = f.channel_key
        GROUP BY s.store_name, c.channel_name
        ORDER BY s.store_name, c.channel_name;
    """,

    "R2_BY_MONTH": """
        SELECT
            d.year,
            d.month,
            s.store_name,
            c.channel_name,
            SUM(f.net_sales) AS net_sales
        FROM fact_sales f
        JOIN dim_date d   ON d.date_key = f.date_key
        JOIN dim_store s  ON s.store_key = f.store_key
        JOIN dim_channel c ON c.channel_key = f.channel_key
        GROUP BY d.year, d.month, s.store_name, c.channel_name
        ORDER BY d.year, d.month, s.store_name, c.channel_name;
    """,

    "R3": """
        SELECT
            p.category,
            p.brand,
            SUM(f.net_sales) AS net_sales,
            SUM(f.quantity)  AS units
        FROM fact_sales f
        JOIN dim_product p ON p.product_key = f.product_key
        GROUP BY p.category, p.brand
        ORDER BY p.category, SUM(f.net_sales) DESC;
    """,

    "R4": """
        SELECT
            pr.promotion_name,
            pr.discount_pct,
            SUM(f.net_sales)      AS net_sales,
            SUM(f.gross_sales)    AS gross_sales,
            SUM(f.discount_amount) AS discount_amount,
            SUM(f.quantity)       AS units
        FROM fact_sales f
        JOIN dim_promotion pr ON pr.promotion_key = f.promotion_key
        GROUP BY pr.promotion_name, pr.discount_pct
        ORDER BY pr.promotion_name;
    """,

    "R5": """
        SELECT
            p.category,
            s.store_name,
            d.year,
            d.month,
            SUM(f.gross_profit)                                   AS gross_profit,
            SUM(f.net_sales)                                      AS net_sales,
            ROUND(
                SUM(f.gross_profit) * 100.0 / NULLIF(SUM(f.net_sales), 0),
                2
            )                                                     AS gross_margin_pct
        FROM fact_sales f
        JOIN dim_product p ON p.product_key = f.product_key
        JOIN dim_store s   ON s.store_key = f.store_key
        JOIN dim_date d    ON d.date_key = f.date_key
        GROUP BY p.category, s.store_name, d.year, d.month
        ORDER BY p.category, s.store_name, d.year, d.month;
    """,
}


def run_all() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        pd.set_option("display.width", 200)
        pd.set_option("display.max_columns", 30)

        def show(title: str, label: str) -> None:
            print(f"\n{'=' * 80}\n{title}\n{'=' * 80}")
            df = pd.read_sql_query(QUERIES[label], conn)
            print(df.to_string(index=False))
            return df

        show("R1 - Monthly net sales trend", "R1")
        show("R2 - Sales by store and channel", "R2")
        show("R3 - Sales and units by category and brand", "R3")
        show("R4 - Promotion performance", "R4")
        show("R5 - Gross profit & margin by category, store, month", "R5")


if __name__ == "__main__":
    run_all()
