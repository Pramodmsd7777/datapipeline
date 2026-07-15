"""
Extract stage: pulls raw data from the source system into memory
as a pandas DataFrame. In a real pipeline this might hit an API,
a database, or cloud storage instead of a local CSV.
"""

import pandas as pd
from config import RAW_CSV_PATH, REQUIRED_COLUMNS
from logger import get_logger

log = get_logger(__name__)


class ExtractionError(Exception):
    """Raised when the source data can't be extracted or is structurally invalid."""


def extract(csv_path=RAW_CSV_PATH) -> pd.DataFrame:
    log.info(f"Extracting data from {csv_path}")

    if not csv_path.exists():
        raise ExtractionError(
            f"Source file not found: {csv_path}. "
            "Run generate_sample_data.py first, or point config.RAW_CSV_PATH "
            "at your own source file."
        )

    df = pd.read_csv(csv_path)
    log.info(f"Extracted {len(df)} raw rows, {len(df.columns)} columns")

    missing_cols = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing_cols:
        raise ExtractionError(f"Source is missing required columns: {missing_cols}")

    return df


if __name__ == "__main__":
    df = extract()
    print(df.head())
