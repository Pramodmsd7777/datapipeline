"""
Basic unit tests for the transform stage.
Run with: python -m pytest tests/ -v   (from the project root)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from transform import transform


def make_df(rows):
    return pd.DataFrame(rows)


def test_drops_missing_customer_name():
    df = make_df([
        {"order_id": 1, "customer_name": "Alice", "product": "Widget", "quantity": 2,
         "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"},
        {"order_id": 2, "customer_name": "", "product": "Widget", "quantity": 2,
         "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"},
    ])
    result = transform(df)
    assert len(result) == 1
    assert result.iloc[0]["customer_name"] == "Alice"


def test_drops_invalid_quantity():
    df = make_df([
        {"order_id": 1, "customer_name": "Alice", "product": "Widget", "quantity": -1,
         "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"},
        {"order_id": 2, "customer_name": "Bob", "product": "Widget", "quantity": 3,
         "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"},
    ])
    result = transform(df)
    assert len(result) == 1
    assert result.iloc[0]["customer_name"] == "Bob"


def test_removes_exact_duplicates():
    row = {"order_id": 1, "customer_name": "Alice", "product": "Widget", "quantity": 2,
           "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"}
    df = make_df([row, row.copy()])
    result = transform(df)
    assert len(result) == 1


def test_normalizes_region_casing():
    df = make_df([
        {"order_id": 1, "customer_name": "Alice", "product": "Widget", "quantity": 2,
         "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"},
    ])
    result = transform(df)
    assert result.iloc[0]["region"] == "North"


def test_computes_total_amount():
    df = make_df([
        {"order_id": 1, "customer_name": "Alice", "product": "Widget", "quantity": 3,
         "unit_price": 10.0, "order_date": "2024-01-01", "region": "north"},
    ])
    result = transform(df)
    assert result.iloc[0]["total_amount"] == 30.0
