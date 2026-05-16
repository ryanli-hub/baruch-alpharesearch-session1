"""
Store a DataFrame to binary format.

The exercise asks:
- as a single file
- sharded by date
- sharded by symbol

We use Parquet, a common binary columnar format for data work.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_utils import delete_random_rows, make_panel, restore_full_index


def clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def main() -> None:
    out = PROJECT_ROOT / "outputs" / "storage"
    out.mkdir(parents=True, exist_ok=True)

    df = make_panel(n_dates=60, n_symbols=50)
    sparse = delete_random_rows(df, frac=0.10)
    full = restore_full_index(sparse, df.index).groupby(level="symbol").ffill()

    # 1. Single binary file.
    single_file = out / "panel_single_file.parquet"
    full.to_parquet(single_file)
    print(f"Saved single file: {single_file}")

    # Prepare a version with date/symbol as normal columns.
    # This makes partitioned storage easier to inspect.
    flat = full.reset_index()

    # 2. Sharded by date.
    by_date = out / "panel_by_date"
    clean_dir(by_date)
    flat.to_parquet(by_date, partition_cols=["date"])
    print(f"Saved partitioned by date: {by_date}")

    # 3. Sharded by symbol.
    by_symbol = out / "panel_by_symbol"
    clean_dir(by_symbol)
    flat.to_parquet(by_symbol, partition_cols=["symbol"])
    print(f"Saved partitioned by symbol: {by_symbol}")

    print("\nTip: run this command to inspect files:")
    print("find outputs/storage -maxdepth 3 -type f | head -20")


if __name__ == "__main__":
    main()
