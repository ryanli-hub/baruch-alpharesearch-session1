"""
Data construction utilities for the pandas benchmark.

The exercise asks for:
- random data
- two-dimensional MultiIndex
- first index dimension: dates, named "date"
- second index dimension: text ticker/symbol, named "symbol"
- delete 10% of rows
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def make_panel(n_dates: int = 250, n_symbols: int = 200, seed: int = 42) -> pd.DataFrame:
    """
    Create a panel-like DataFrame.

    Panel data means data indexed by two dimensions:
    - date: time dimension
    - symbol: asset/ticker dimension

    Example index:
        2026-01-01, A000
        2026-01-01, A001
        2026-01-02, A000
        ...
    """
    rng = np.random.default_rng(seed)

    dates = pd.bdate_range("2026-01-01", periods=n_dates, name="date")
    symbols = pd.Index([f"A{i:04d}" for i in range(n_symbols)], name="symbol")

    index = pd.MultiIndex.from_product([dates, symbols], names=["date", "symbol"])

    df = pd.DataFrame(
        {
            "feature_1": rng.normal(size=len(index)),
            "feature_2": rng.normal(size=len(index)),
            "feature_3": rng.normal(size=len(index)),
        },
        index=index,
    )
    return df


def delete_random_rows(df: pd.DataFrame, frac: float = 0.10, seed: int = 42) -> pd.DataFrame:
    """
    Delete a fraction of rows.

    This creates a sparse panel: some date-symbol pairs are missing.
    We later reindex back to the full panel and forward-fill the missing values.
    """
    rng = np.random.default_rng(seed)
    keep_mask = rng.random(len(df)) > frac
    return df.loc[keep_mask].sort_index()


def restore_full_index(df_sparse: pd.DataFrame, full_index: pd.MultiIndex) -> pd.DataFrame:
    """
    Put missing date-symbol rows back as NaN rows.

    Forward fill can only fill explicit missing values.
    If a row is completely absent, we first need to reindex.
    """
    return df_sparse.reindex(full_index).sort_index()
