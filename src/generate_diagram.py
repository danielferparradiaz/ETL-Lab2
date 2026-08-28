"""Generate the Star Schema diagram (docs/star_schema.png) using Matplotlib."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from src.config import STAR_SCHEMA_IMG

WHITE = "#ffffff"
FACT_C = "#fde9d9"
DIM_C = "#d9e9fb"
EDGE = "#666666"


def box(ax, x, y, w, h, title, lines, facecolor):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02",
        linewidth=1.2, edgecolor=EDGE, facecolor=facecolor,
    ))
    ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="top",
            fontweight="bold", fontsize=11)
    body = "\n".join(lines)
    ax.text(x + w / 2, y + h - 0.55, body, ha="center", va="top", fontsize=8.5)


def main():
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis("off")

    # Fact table (center, wider)
    box(ax, 5.1, 3.1, 3.8, 3.3, "fact_sales", [
        "PK sales_fact_key",
        "FK date_key",
        "FK product_key",
        "FK store_key",
        "FK channel_key",
        "FK promotion_key",
        "transaction_id, sale_line_id",
        "quantity, gross_sales, net_sales",
        "discount_amount, cost_amount",
        "gross_profit",
    ], FACT_C)

    # Dimension tables
    box(ax, 0.4, 6.4, 3.0, 1.9, "dim_date", [
        "PK date_key",
        "full_date (UNIQUE)",
        "year, month, month_name",
        "quarter, day_of_month",
        "day_of_week",
    ], DIM_C)

    box(ax, 0.4, 3.3, 3.0, 1.9, "dim_product", [
        "PK product_key",
        "product_id (UNIQUE)",
        "product_name",
        "category, brand",
    ], DIM_C)

    box(ax, 0.4, 0.3, 3.0, 1.9, "dim_channel", [
        "PK channel_key",
        "channel_id (UNIQUE)",
        "channel_name",
    ], DIM_C)

    box(ax, 10.6, 6.4, 3.0, 1.9, "dim_store", [
        "PK store_key",
        "store_id (UNIQUE)",
        "store_name, city, region",
        "channel_id",
    ], DIM_C)

    box(ax, 10.6, 3.3, 3.0, 1.9, "dim_promotion", [
        "PK promotion_key",
        "promotion_id (UNIQUE)",
        "promotion_name",
        "discount_pct",
    ], DIM_C)

    # Relationships (fact line center)
    fx, fy = 7.0, 3.1
    props = dict(arrowstyle="<->", color=EDGE, lw=1.2)

    ax.annotate("", xy=(1.9, 6.4), xytext=(1.9, fy + 3.3 / 2),
                arrowprops=props)
    ax.text(2.1, 5.0, "1:N", fontsize=9, color=EDGE)

    ax.annotate("", xy=(1.9, 3.3), xytext=(1.9, fy + 3.3 / 2),
                arrowprops=props)
    ax.text(2.1, 3.4, "1:N", fontsize=9, color=EDGE)

    ax.annotate("", xy=(3.4, 4.75), xytext=(5.1, 4.75), arrowprops=props)
    ax.text(4.2, 4.5, "1:N", fontsize=9, color=EDGE)

    ax.annotate("", xy=(10.6, 4.75), xytext=(8.9, 4.75), arrowprops=props)
    ax.text(9.7, 4.5, "1:N", fontsize=9, color=EDGE)

    ax.annotate("", xy=(12.1, 3.3), xytext=(12.1, fy + 3.3 / 2),
                arrowprops=props)
    ax.text(12.4, 3.4, "1:N", fontsize=9, color=EDGE)

    ax.set_title("Star Schema - Retail Technology Sales DW\n"
                 "Fact grain: one row per sales line",
                 fontsize=13, fontweight="bold")

    STAR_SCHEMA_IMG.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(STAR_SCHEMA_IMG, dpi=130)
    plt.close(fig)
    print("Saved", STAR_SCHEMA_IMG)


if __name__ == "__main__":
    main()
