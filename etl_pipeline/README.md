# ETL Pipeline

A small, well-structured ETL (Extract, Transform, Load) pipeline that simulates
a real data engineering workflow: pulling messy operational data, cleaning and
validating it, and loading it into an analytics-ready SQLite warehouse.

## What it does

- **Extract** (`extract.py`) — reads raw sales data from a CSV source, validates
  the schema exists.
- **Transform** (`transform.py`) — cleans and validates the data:
  - Normalizes text casing/whitespace
  - Drops rows with missing customer names
  - Parses and validates dates, drops unparseable ones
  - Validates quantity/price ranges
  - Removes exact duplicate rows
  - Derives `total_amount` and `order_month` columns
- **Load** (`load.py`) — writes the clean data into a SQLite table
  (`warehouse.db`), verifies the row count, and drops a CSV snapshot for
  quick inspection.
- **Pipeline** (`pipeline.py`) — orchestrates all three stages with timing,
  logging, and error handling.

Every stage logs to both the console and `logs/etl_pipeline.log`.

## Project structure

```
etl_pipeline/
├── config.py              # paths, thresholds, settings
├── logger.py               # shared logging setup
├── generate_sample_data.py # creates a messy sample source CSV
├── extract.py
├── transform.py
├── load.py
├── pipeline.py              # run this to execute the full pipeline
├── tests/
│   └── test_transform.py
├── data/
│   ├── raw/                 # source CSV lands here
│   └── processed/           # cleaned CSV snapshot lands here
├── logs/
└── requirements.txt
```

## Quickstart

```bash
pip install -r requirements.txt

# Generate a realistic messy sample dataset (500 rows with some
# bad data mixed in, to exercise the cleaning logic)
python generate_sample_data.py

# Run the full pipeline
python pipeline.py
```

After running, check:
- `warehouse.db` — the SQLite database (query with any SQLite client)
- `data/processed/sales_fact.csv` — clean data snapshot
- `logs/etl_pipeline.log` — full run log

## Running tests

```bash
python -m pytest tests/ -v
```

## Using your own data

Point `config.RAW_CSV_PATH` at your own CSV. It must contain these columns:
`order_id, customer_name, product, quantity, unit_price, order_date, region`.

## Extending this pipeline

Ideas for taking this further:
- Swap the CSV extract for a REST API call or a database query
- Swap SQLite for Postgres/Snowflake by changing the `load.py` connection
- Add incremental loading (only new/changed rows) instead of full replace
- Add a scheduler (cron, Airflow, Prefect) to run it on a cadence
- Add data quality metrics/alerting (e.g., alert if >10% rows rejected)
