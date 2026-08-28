"""Orchestrate the full build: schema -> dimensions -> fact -> validate.

Load order guarantees referential integrity:
  1. create schema (tables, PK/FK)
  2. load dimensions first (generate surrogate keys)
  3. load fact table (map source ids -> surrogate keys, compute measures)
"""

import logging
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sqlite3

from src.config import DB_PATH, LOG_FILE
from src.create_schema import create_schema
from src.load_dimensions import load_dimensions
from src.load_fact import load_fact


def setup_logging() -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    fmt = "%(asctime)s | %(levelname)-8s | %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=fmt,
        handlers=[
            logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def main() -> None:
    setup_logging()
    log = logging.getLogger("etl")
    t0 = time.perf_counter()

    log.info("=== LAB 2 - DIMENSIONAL DW (STAR SCHEMA) ===")
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        log.info("[SCHEMA] creating star schema (dims + fact, PK/FK)")
        create_schema(conn)

        log.info("[DIMENSIONS] loading dimensions first (surrogate keys)")
        maps = load_dimensions(conn)
        for kind in ("date", "product", "store", "channel", "promotion"):
            log.info("[DIMENSIONS] %-10s -> %d rows", kind, len(maps[kind]))

        log.info("[FACT] mapping source ids -> surrogate keys and computing measures")
        n = load_fact(conn, maps)
        log.info("[FACT] fact_sales loaded with %d rows (grain: sales line)", n)

        total = conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
        checks = {
            "dim_date": conn.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0],
            "dim_product": conn.execute("SELECT COUNT(*) FROM dim_product").fetchone()[0],
            "dim_store": conn.execute("SELECT COUNT(*) FROM dim_store").fetchone()[0],
            "dim_channel": conn.execute("SELECT COUNT(*) FROM dim_channel").fetchone()[0],
            "dim_promotion": conn.execute("SELECT COUNT(*) FROM dim_promotion").fetchone()[0],
        }
        for name, cnt in checks.items():
            log.info("[CHECK] %-14s %d rows", name, cnt)
        log.info("[CHECK] fact_sales total: %d rows", total)

    elapsed = time.perf_counter() - t0
    log.info("[DONE] build completed in %.2f s at %s", elapsed, DB_PATH)
    log.info("[NEXT] run: python -m src.queries  |  python -m src.visualizations")


if __name__ == "__main__":
    main()
