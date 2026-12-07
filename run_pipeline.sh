#!/usr/bin/env bash
# Runs the full ETL pipeline: Extract -> Transform -> Load
set -e                      # stop immediately if any step fails
cd "$(dirname "$0")"        # always run from the project root

echo "=== [1/3] Extract ==="
python -m etl_scripts.extract

echo "=== [2/3] Transform ==="
python -m etl_scripts.transform

echo "=== [3/3] Load ==="
python -m etl_scripts.load_to_postgres

echo "=== Pipeline finished successfully ==="