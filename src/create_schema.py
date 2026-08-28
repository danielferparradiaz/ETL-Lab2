"""Create the star schema (dimensions + fact table) in SQLite.

Every table is justified by at least one business requirement:
  - dim_date      -> R1 (monthly trend), R2 (over time), R5 (month)
  - dim_product   -> R3 (category/brand), R5 (category)
  - dim_store     -> R2 (by store), R5 (by store)
  - dim_channel   -> R2 (by channel)
  - dim_promotion -> R4 (promotion performance)
  - fact_sales    -> all requirements (measures)
"""

import sqlite3

from .config import DB_PATH

SCHEMA_SQL = """
-- ---------- Dimension: DATE ----------
CREATE TABLE IF NOT EXISTS dim_date (
    date_key     INTEGER PRIMARY KEY,
    full_date    TEXT    NOT NULL UNIQUE,
    year         INTEGER NOT NULL,
    month        INTEGER NOT NULL,
    month_name   TEXT    NOT NULL,
    quarter      INTEGER NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week  TEXT    NOT NULL
);

-- ---------- Dimension: PRODUCT ----------
CREATE TABLE IF NOT EXISTS dim_product (
    product_key  INTEGER PRIMARY KEY,
    product_id   TEXT    NOT NULL UNIQUE,
    product_name TEXT    NOT NULL,
    category     TEXT    NOT NULL,
    brand        TEXT    NOT NULL
);

-- ---------- Dimension: STORE ----------
CREATE TABLE IF NOT EXISTS dim_store (
    store_key    INTEGER PRIMARY KEY,
    store_id     TEXT    NOT NULL UNIQUE,
    store_name   TEXT    NOT NULL,
    city         TEXT    NOT NULL,
    region       TEXT    NOT NULL,
    channel_id   TEXT    NOT NULL
);

-- ---------- Dimension: CHANNEL ----------
CREATE TABLE IF NOT EXISTS dim_channel (
    channel_key  INTEGER PRIMARY KEY,
    channel_id   TEXT    NOT NULL UNIQUE,
    channel_name TEXT    NOT NULL
);

-- ---------- Dimension: PROMOTION ----------
CREATE TABLE IF NOT EXISTS dim_promotion (
    promotion_key  INTEGER PRIMARY KEY,
    promotion_id   TEXT    NOT NULL UNIQUE,
    promotion_name TEXT    NOT NULL,
    discount_pct   REAL    NOT NULL
);

-- ---------- Fact: SALES ----------
CREATE TABLE IF NOT EXISTS fact_sales (
    sales_fact_key INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id TEXT    NOT NULL,
    sale_line_id   TEXT    NOT NULL,
    date_key       INTEGER NOT NULL REFERENCES dim_date(date_key),
    product_key    INTEGER NOT NULL REFERENCES dim_product(product_key),
    store_key      INTEGER NOT NULL REFERENCES dim_store(store_key),
    channel_key    INTEGER NOT NULL REFERENCES dim_channel(channel_key),
    promotion_key  INTEGER NOT NULL REFERENCES dim_promotion(promotion_key),
    quantity       INTEGER NOT NULL,
    gross_sales    REAL    NOT NULL,
    net_sales      REAL    NOT NULL,
    discount_amount REAL   NOT NULL,
    cost_amount    REAL    NOT NULL,
    gross_profit   REAL    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fact_date      ON fact_sales(date_key);
CREATE INDEX IF NOT EXISTS idx_fact_product   ON fact_sales(product_key);
CREATE INDEX IF NOT EXISTS idx_fact_store     ON fact_sales(store_key);
CREATE INDEX IF NOT EXISTS idx_fact_channel   ON fact_sales(channel_key);
CREATE INDEX IF NOT EXISTS idx_fact_promotion ON fact_sales(promotion_key);
"""


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    conn.commit()


if __name__ == "__main__":
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        create_schema(conn)
    print(f"Schema created in {DB_PATH}")
