"""
Transform stage: cleans, validates, deduplicates, and enriches
the raw data so it's analytics-ready before loading.
"""

import pandas as pd
from config import MIN_QUANTITY, MAX_REASONABLE_UNIT_PRICE
from logger import get_logger

log = get_logger(__name__)


def transform(df: pd.DataFrame) -> pd.DataFrame:
    start_count = len(df)
    log.info(f"Starting transform on {start_count} rows")

    df = df.copy()

    # 1. Normalize text fields (trim whitespace, consistent casing)
    df["region"] = df["region"].astype(str).str.strip().str.title()
    df["customer_name"] = df["customer_name"].astype(str).str.strip()
    df["product"] = df["product"].astype(str).str.strip()

    # 2. Drop rows with missing critical fields
    before = len(df)
    df = df[df["customer_name"].ne("") & df["customer_name"].ne("nan")]
    dropped_missing = before - len(df)
    if dropped_missing:
        log.warning(f"Dropped {dropped_missing} rows with missing customer_name")

    # 3. Coerce and validate order_date
    before = len(df)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    invalid_dates = df["order_date"].isna().sum()
    df = df.dropna(subset=["order_date"])
    if invalid_dates:
        log.warning(f"Dropped {invalid_dates} rows with unparseable order_date")

    # 4. Validate numeric fields (quantity must be positive, price within reason)
    before = len(df)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df = df[
        (df["quantity"] >= MIN_QUANTITY)
        & (df["unit_price"] > 0)
        & (df["unit_price"] <= MAX_REASONABLE_UNIT_PRICE)
    ]
    dropped_invalid_numeric = before - len(df)
    if dropped_invalid_numeric:
        log.warning(f"Dropped {dropped_invalid_numeric} rows with invalid quantity/price")

    # 5. Remove exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    dropped_dupes = before - len(df)
    if dropped_dupes:
        log.warning(f"Dropped {dropped_dupes} exact duplicate rows")

    # 6. Enrich: derived columns
    df["total_amount"] = (df["quantity"] * df["unit_price"]).round(2)
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    df = df.sort_values("order_date").reset_index(drop=True)

    end_count = len(df)
    log.info(
        f"Transform complete: {start_count} -> {end_count} rows "
        f"({start_count - end_count} removed, "
        f"{(start_count - end_count) / start_count:.1%} rejected)"
    )

    return df


if __name__ == "__main__":
    from extract import extract
    df = transform(extract())
    print(df.head())
    print(df.describe(include="all"))
