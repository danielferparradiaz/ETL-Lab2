"""Load the fact table after all dimension surrogate keys are available.

Each source transaction line is mapped to its dimension surrogate keys and
only the measures required by the business requirements are calculated:
  quantity        = source quantity
  gross_sales     = quantity * list_price
  net_sales       = quantity * unit_price_sale
  discount_amount = gross_sales - net_sales
  cost_amount     = quantity * unit_cost
  gross_profit    = net_sales - cost_amount

Gross margin (%) is intentionally NOT stored; it is a query-time calculation.
"""

import json
import sqlite3

import pandas as pd

from .config import REFERENCE_JSON, TRANSACTIONS_CSV


def _build_lookup(ref: dict, key: str) -> dict:
    """Build id -> item lookup. `key` is the JSON collection name (plural)."""
    id_field = "product_id" if key == "products" else f"{key[:-1]}_id"
    return {item[id_field]: item for item in ref[key]}


def load_fact(conn: sqlite3.Connection, maps: dict) -> int:
    trans = pd.read_csv(TRANSACTIONS_CSV, dtype=str)
    with open(REFERENCE_JSON, encoding="utf-8") as fh:
        ref = json.load(fh)

    products = _build_lookup(ref, "products")

    rows = []
    for r in trans.itertuples(index=False):
        product = products[r.product_id]
        quantity = int(r.quantity)
        unit_price_sale = float(r.unit_price_sale)

        gross_sales = quantity * product["list_price"]
        net_sales = quantity * unit_price_sale
        discount_amount = gross_sales - net_sales
        cost_amount = quantity * product["unit_cost"]
        gross_profit = net_sales - cost_amount

        rows.append((
            r.transaction_id,
            r.sale_line_id,
            maps["date"][r.sale_date],
            maps["product"][r.product_id],
            maps["store"][r.store_id],
            maps["channel"][r.channel_id],
            maps["promotion"][r.promotion_id],
            quantity,
            gross_sales,
            net_sales,
            discount_amount,
            cost_amount,
            gross_profit,
        ))

    conn.executemany(
        "INSERT INTO fact_sales ("
        " transaction_id, sale_line_id, date_key, product_key, store_key, "
        " channel_key, promotion_key, quantity, gross_sales, net_sales, "
        " discount_amount, cost_amount, gross_profit) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    return len(rows)


if __name__ == "__main__":
    from .load_dimensions import load_dimensions

    with sqlite3.connect(DB_PATH) as conn:
        maps = load_dimensions(conn)
        n = load_fact(conn, maps)
        print(f"Fact table loaded with {n} rows.")
