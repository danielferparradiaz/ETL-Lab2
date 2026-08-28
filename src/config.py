from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "database"
DOCS_DIR = BASE_DIR / "docs"

TRANSACTIONS_CSV = DATA_DIR / "sales_transactions.csv"
REFERENCE_JSON = DATA_DIR / "reference_data.json"

DB_PATH = DB_DIR / "retail_dw.db"

STAR_SCHEMA_IMG = DOCS_DIR / "star_schema.png"

LOG_FILE = BASE_DIR / "logs" / "pipeline.log"
