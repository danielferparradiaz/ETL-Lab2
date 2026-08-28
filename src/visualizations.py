"""Generate exactly two analytical charts, both queried from the Data Warehouse.

  Visualization 1 (temporal, R1): monthly net sales trend.
  Visualization 2 (comparative, R2): net sales by store vs channel.

These charts prove the Data Warehouse supports analysis; chart design is not
the focus of the laboratory.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.config import DB_PATH, DOCS_DIR
from src.queries import QUERIES

CHART1 = DOCS_DIR / "chart_monthly_net_sales.png"
CHART2 = DOCS_DIR / "chart_sales_by_store_channel.png"


def chart_monthly_trend(conn) -> None:
    df = conn.execute(
        """
        SELECT d.year, d.month, d.month_name, SUM(f.net_sales) AS net_sales
        FROM fact_sales f
        JOIN dim_date d ON d.date_key = f.date_key
        GROUP BY d.year, d.month, d.month_name
        ORDER BY d.year, d.month
        """
    ).fetchall()
    months = [f"{r[1]:02d} {r[2][:3]}" for r in df]
    sales = [r[3] / 1_000_000 for r in df]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(months, sales, marker="o", linewidth=2)
    ax.set_title("R1 - Monthly Net Sales Trend (COP millions)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Net Sales (millions COP)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHART1, dpi=120)
    plt.close(fig)
    print("Saved", CHART1)


def chart_store_channel(conn) -> None:
    df = conn.execute(
        """
        SELECT s.store_name, c.channel_name, SUM(f.net_sales) AS net_sales
        FROM fact_sales f
        JOIN dim_store s   ON s.store_key = f.store_key
        JOIN dim_channel c ON c.channel_key = f.channel_key
        GROUP BY s.store_name, c.channel_name
        ORDER BY net_sales DESC
        """
    ).fetchall()
    labels = [f"{r[0]} ({r[1]})" for r in df]
    values = [r[2] / 1_000_000 for r in df]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, values, color=["#4C72B0", "#55A868", "#C44E52"])
    ax.bar_label(bars, fmt="%.1f")
    ax.set_title("R2 - Net Sales by Store and Channel (COP millions)")
    ax.set_ylabel("Net Sales (millions COP)")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHART2, dpi=120)
    plt.close(fig)
    print("Saved", CHART2)


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        chart_monthly_trend(conn)
        chart_store_channel(conn)


if __name__ == "__main__":
    main()
