"""
Generates a realistic, slightly messy raw CSV to simulate data
coming from an upstream operational system (missing values,
duplicate rows, inconsistent casing, bad types).

Run this once before the pipeline if you don't have your own source data:
    python generate_sample_data.py
"""

import csv
import random
from datetime import datetime, timedelta
from config import RAW_CSV_PATH, RAW_DATA_DIR

random.seed(42)

PRODUCTS = ["Widget A", "Widget B", "Gadget X", "Gadget Y", "Gizmo Pro", "Gizmo Lite"]
REGIONS = ["North", "South", "East", "West", "north", "EAST "]  # intentionally messy casing
CUSTOMERS = [
    "Alice Johnson", "Bob Smith", "Carla Diaz", "David Lee",
    "Erin Walsh", "Frank Ito", "Grace Kim", "Hassan Ali",
]


def random_date(start_days_ago=180, end_days_ago=0):
    start = datetime.now() - timedelta(days=start_days_ago)
    end = datetime.now() - timedelta(days=end_days_ago)
    delta = end - start
    random_offset = random.randint(0, delta.days)
    return (start + timedelta(days=random_offset)).strftime("%Y-%m-%d")


def generate_rows(n=500):
    rows = []
    for i in range(1, n + 1):
        quantity = random.choice([1, 2, 3, 5, 10, -1, 0])  # includes invalid values
        unit_price = round(random.uniform(5, 500), 2)

        # Occasionally inject missing/malformed data to mimic real sources
        customer = random.choice(CUSTOMERS)
        if random.random() < 0.03:
            customer = ""  # missing customer name

        order_date = random_date()
        if random.random() < 0.02:
            order_date = "not_a_date"  # malformed date

        rows.append({
            "order_id": i,
            "customer_name": customer,
            "product": random.choice(PRODUCTS),
            "quantity": quantity,
            "unit_price": unit_price,
            "order_date": order_date,
            "region": random.choice(REGIONS),
        })

    # Inject a handful of exact duplicate rows
    for _ in range(8):
        rows.append(random.choice(rows).copy())

    return rows


def main():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()

    fieldnames = ["order_id", "customer_name", "product", "quantity",
                  "unit_price", "order_date", "region"]

    with open(RAW_CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} rows -> {RAW_CSV_PATH}")


if __name__ == "__main__":
    main()
