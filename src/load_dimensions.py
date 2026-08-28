"""Load the dimension tables and generate surrogate keys.

Dimensions are loaded BEFORE the fact table so that the fact load can map
source identifiers to the generated surrogate keys (referential integrity).
Returns mapping dictionaries: source_id -> surrogate_key for products,
stores, channels and promotions; plus a calendar of all sale dates.
"""

import json
import sqlite3
from datetime import datetime

import pandas as pd

from .config import REFERENCE_JSON, TRANSACTIONS_CSV

MONTH_NAMES = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December",
}
DAY_NAMES = {
    0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday",
    4: "Friday", 5: "Saturday", 6: "Sunday",
}


def load_date_dimension(conn: sqlite3.Connection) -> dict[str, int]:
    """Build dim_date from the distinct sale dates found in the transactions."""
    trans = pd.read_csv(TRANSACTIONS_CSV, dtype={"sale_date": str})
    dates = sorted(trans["sale_date"].unique())

    calendar = {}
    rows = []
    for key, full_date in enumerate(dates, start=1):
        dt = datetime.strptime(full_date, "%Y-%m-%d")
        calendar[full_date] = key
        rows.append((
            key,
            full_date,
            dt.year,
            dt.month,
            MONTH_NAMES[dt.month],
            (dt.month - 1) // 3 + 1,
            dt.day,
            DAY_NAMES[dt.weekday()],
        ))

    conn.executemany(
        "INSERT OR REPLACE INTO dim_date "
        "(date_key, full_date, year, month, month_name, quarter, "
        " day_of_month, day_of_week) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    return calendar


def load_reference_dimensions(conn: sqlite3.Connection) -> dict:
    """Load products, stores, channels, promotions and return id->key maps."""
    with open(REFERENCE_JSON, encoding="utf-8") as fh:
        ref = json.load(fh)

    maps = {}

    maps["product"] = {}
    cursor = conn.execute("SELECT MAX(product_key) FROM dim_product")
    start_key = (cursor.fetchone()[0] or 0) + 1
    rows = []
    for i, p in enumerate(ref["products"]):
        key = start_key + i
        maps["product"][p["product_id"]] = key
        rows.append((key, p["product_id"], p["product_name"], p["category"], p["brand"]))
    conn.executemany(
        "INSERT OR REPLACE INTO dim_product "
        "(product_key, product_id, product_name, category, brand) "
        "VALUES (?, ?, ?, ?, ?)",
        rows,
    )

    maps["store"] = {}
    cursor = conn.execute("SELECT MAX(store_key) FROM dim_store")
    start_key = (cursor.fetchone()[0] or 0) + 1
    rows = []
    for i, s in enumerate(ref["stores"]):
        key = start_key + i
        maps["store"][s["store_id"]] = key
        rows.append((key, s["store_id"], s["store_name"], s["city"],
                     s["region"], s["channel_id"]))
    conn.executemany(
        "INSERT OR REPLACE INTO dim_store "
        "(store_key, store_id, store_name, city, region, channel_id) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )

    maps["channel"] = {}
    cursor = conn.execute("SELECT MAX(channel_key) FROM dim_channel")
    start_key = (cursor.fetchone()[0] or 0) + 1
    rows = []
    for i, c in enumerate(ref["channels"]):
        key = start_key + i
        maps["channel"][c["channel_id"]] = key
        rows.append((key, c["channel_id"], c["channel_name"]))
    conn.executemany(
        "INSERT OR REPLACE INTO dim_channel "
        "(channel_key, channel_id, channel_name) VALUES (?, ?, ?)",
        rows,
    )

    maps["promotion"] = {}
    cursor = conn.execute("SELECT MAX(promotion_key) FROM dim_promotion")
    start_key = (cursor.fetchone()[0] or 0) + 1
    rows = []
    for i, pr in enumerate(ref["promotions"]):
        key = start_key + i
        maps["promotion"][pr["promotion_id"]] = key
        rows.append((key, pr["promotion_id"], pr["promotion_name"], pr["discount_pct"]))
    conn.executemany(
        "INSERT OR REPLACE INTO dim_promotion "
        "(promotion_key, promotion_id, promotion_name, discount_pct) "
        "VALUES (?, ?, ?, ?)",
        rows,
    )

    conn.commit()
    return maps


def load_dimensions(conn: sqlite3.Connection) -> dict:
    """Load all dimensions; returns mapping dicts used by the fact loader."""
    calendar = load_date_dimension(conn)
    maps = load_reference_dimensions(conn)
    maps["date"] = calendar
    return maps


if __name__ == "__main__":
    with sqlite3.connect(DB_PATH) as conn:
        maps = load_dimensions(conn)
        print("Dimensions loaded.")
        for kind in ("date", "product", "store", "channel", "promotion"):
            print(f"  {kind:10s}: {len(maps[kind])} rows")
