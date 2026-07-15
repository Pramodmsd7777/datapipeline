"""
Load stage: writes the cleaned, transformed DataFrame into a
SQLite data warehouse table, plus a CSV snapshot for easy inspection.
"""

import sqlite3
import pandas as pd
from config import DB_PATH, TABLE_NAME, PROCESSED_DATA_DIR
from logger import get_logger

log = get_logger(__name__)


def load(df: pd.DataFrame, db_path=DB_PATH, table_name=TABLE_NAME) -> None:
    log.info(f"Loading {len(df)} rows into {db_path} (table: {table_name})")

    conn = sqlite3.connect(db_path)
    try:
        df.to_sql(table_name, conn, if_exists="replace", index=False)

        # Basic sanity check: row count in DB matches what we intended to write
        loaded_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        if loaded_count != len(df):
            raise RuntimeError(
                f"Load verification failed: expected {len(df)} rows, "
                f"found {loaded_count} in table"
            )
        log.info(f"Load verified: {loaded_count} rows in {table_name}")
    finally:
        conn.close()

    # Also drop a CSV snapshot for quick human inspection
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    snapshot_path = PROCESSED_DATA_DIR / f"{table_name}.csv"
    df.to_csv(snapshot_path, index=False)
    log.info(f"Wrote processed snapshot to {snapshot_path}")


if __name__ == "__main__":
    from extract import extract
    from transform import transform
    load(transform(extract()))
