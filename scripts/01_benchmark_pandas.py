"""
Benchmark pandas forward-fill approaches.

Run:
    python scripts/01_benchmark_pandas.py

Concepts:
- MultiIndex: an index with multiple levels, here (date, symbol)
- forward fill / ffill: replace a missing value with the most recent previous value
- benchmark: measure running time so we know which method is faster
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make src/ importable when running from project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.data_utils import delete_random_rows, make_panel, restore_full_index
from src.timing_utils import timed


N_DATES = 250
N_SYMBOLS = 200


@timed
def ffill_loop(df_full: pd.DataFrame) -> pd.DataFrame:
    """
    Slow, beginner-readable method:
    loop over symbols one by one and call ffill.

    This is usually not ideal in pandas because Python loops add overhead.
    """
    pieces = []
    symbols = df_full.index.get_level_values("symbol").unique()

    for symbol in symbols:
        one_symbol = df_full.xs(symbol, level="symbol", drop_level=False)
        pieces.append(one_symbol.ffill())

    return pd.concat(pieces).sort_index()


@timed
def ffill_apply(df_full: pd.DataFrame) -> pd.DataFrame:
    """
    Use pandas apply.

    apply is convenient, but it can still be slower than more specialized operations.
    """
    return (
        df_full
        .groupby(level="symbol", group_keys=False)
        .apply(lambda one_symbol: one_symbol.ffill())
        .sort_index()
    )


@timed
def ffill_groupby(df_full: pd.DataFrame) -> pd.DataFrame:
    """
    Usually a cleaner pandas method.

    groupby(level="symbol") means:
    for each ticker/symbol, forward-fill down the date direction.
    """
    return df_full.groupby(level="symbol").ffill().sort_index()


@timed
def ffill_unstack_stack(df_full: pd.DataFrame) -> pd.DataFrame:
    """
    Convert the sparse MultiIndex DataFrame into a wide dense matrix, fill, then convert back.

    unstack("symbol"):
        index becomes date
        columns become feature-symbol pairs

    This is often fast when the data are panel-shaped and fit in memory.
    """
    wide = df_full.unstack("symbol")
    filled_wide = wide.ffill()
    long = filled_wide.stack("symbol", dropna=False)
    return long.sort_index()


def main() -> None:
    print("Creating random panel data...")
    df = make_panel(n_dates=N_DATES, n_symbols=N_SYMBOLS)
    print(f"Original shape: {df.shape}")

    print("Deleting 10% of rows...")
    sparse = delete_random_rows(df, frac=0.10)
    print(f"Sparse shape after deletion: {sparse.shape}")

    print("Restoring full index so deleted rows become NaN...")
    full = restore_full_index(sparse, df.index)
    print(f"Full shape after reindex: {full.shape}")
    print(f"Missing values before ffill: {int(full.isna().sum().sum())}")

    print("\nRunning benchmarks:")
    r1 = ffill_loop(full)
    r2 = ffill_apply(full)
    r3 = ffill_groupby(full)
    r4 = ffill_unstack_stack(full)

    print("\nChecking that results have the same shape:")
    print("loop:", r1.shape)
    print("apply:", r2.shape)
    print("groupby:", r3.shape)
    print("unstack/stack:", r4.shape)

    output_path = PROJECT_ROOT / "outputs" / "benchmark_result.parquet"
    output_path.parent.mkdir(exist_ok=True)
    r3.to_parquet(output_path)
    print(f"\nSaved one filled result to: {output_path}")


if __name__ == "__main__":
    main()
