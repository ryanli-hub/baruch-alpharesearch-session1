#!/usr/bin/env bash
set -e

python scripts/01_benchmark_pandas.py
python scripts/02_store_binary.py
python scripts/03_parallelization.py
python scripts/04_scheduler.py
