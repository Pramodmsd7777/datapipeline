"""
Pipeline orchestrator: runs Extract -> Transform -> Load end to end,
with timing, error handling, and a summary report at the end.

Usage:
    python pipeline.py
"""

import sys
import time
from extract import extract, ExtractionError
from transform import transform
from load import load
from logger import get_logger

log = get_logger("pipeline")


def run_pipeline() -> int:
    pipeline_start = time.time()
    log.info("=" * 60)
    log.info("ETL PIPELINE START")
    log.info("=" * 60)

    try:
        t0 = time.time()
        raw_df = extract()
        log.info(f"[EXTRACT] done in {time.time() - t0:.2f}s -> {len(raw_df)} rows")

        t0 = time.time()
        clean_df = transform(raw_df)
        log.info(f"[TRANSFORM] done in {time.time() - t0:.2f}s -> {len(clean_df)} rows")

        t0 = time.time()
        load(clean_df)
        log.info(f"[LOAD] done in {time.time() - t0:.2f}s")

    except ExtractionError as e:
        log.error(f"Pipeline aborted during extraction: {e}")
        return 1
    except Exception as e:
        log.exception(f"Pipeline failed unexpectedly: {e}")
        return 1

    total_time = time.time() - pipeline_start
    log.info("=" * 60)
    log.info(f"ETL PIPELINE SUCCESS — completed in {total_time:.2f}s")
    log.info(f"  Rows extracted:  {len(raw_df)}")
    log.info(f"  Rows loaded:     {len(clean_df)}")
    log.info(f"  Rows rejected:   {len(raw_df) - len(clean_df)}")
    log.info("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
