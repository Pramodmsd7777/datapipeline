"""
Central configuration for the ETL pipeline.
Adjust paths, database settings, and pipeline behavior here.
"""

import os
from pathlib import Path

# --- Project paths ---
BASE_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
LOG_DIR = BASE_DIR / "logs"

# --- Source data ---
RAW_CSV_PATH = RAW_DATA_DIR / "sales_raw.csv"

# --- Destination database ---
DB_PATH = BASE_DIR / "warehouse.db"
TABLE_NAME = "sales_fact"

# --- Logging ---
LOG_LEVEL = os.environ.get("ETL_LOG_LEVEL", "INFO")
LOG_FILE = LOG_DIR / "etl_pipeline.log"

# --- Transform rules ---
REQUIRED_COLUMNS = [
    "order_id",
    "customer_name",
    "product",
    "quantity",
    "unit_price",
    "order_date",
    "region",
]

# Minimum acceptable row quality thresholds
MIN_QUANTITY = 1
MAX_REASONABLE_UNIT_PRICE = 100_000
