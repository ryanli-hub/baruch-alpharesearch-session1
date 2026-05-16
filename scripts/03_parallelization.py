"""
Practice parallelization.

The exercise asks:
- create a function that computes a daily average
- parallelize function using multiprocessing
- parallelize function using multithreading
- create a local Ray cluster
- parallelize by day using Ray cluster
- create a remote Ray cluster

This script implements local versions. For a true remote Ray cluster, see the README/tutorial.
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.data_utils import make_panel
from src.timing_utils import timed


def daily_average_one_day(item: tuple[pd.Timestamp, pd.DataFrame]) -> tuple[pd.Timestamp, pd.Series]:
    """
    Compute average feature values for one day.

    Input:
        item = (date, small DataFrame for that date)

    Output:
        (date, average values)
    """
    date, one_day_df = item
    return date, one_day_df.mean(numeric_only=True)


def to_result_frame(results: list[tuple[pd.Timestamp, pd.Series]]) -> pd.DataFrame:
    """
    Convert list of (date, Series) into a DataFrame indexed by date.
    """
    return pd.DataFrame({date: values for date, values in results}).T.sort_index()


@timed
def serial_daily_average(day_items: list[tuple[pd.Timestamp, pd.DataFrame]]) -> pd.DataFrame:
    results = [daily_average_one_day(item) for item in day_items]
    return to_result_frame(results)


@timed
def multiprocessing_daily_average(day_items: list[tuple[pd.Timestamp, pd.DataFrame]]) -> pd.DataFrame:
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(daily_average_one_day, day_items))
    return to_result_frame(results)


@timed
def multithreading_daily_average(day_items: list[tuple[pd.Timestamp, pd.DataFrame]]) -> pd.DataFrame:
    with ThreadPoolExecutor() as executor:
        results = list(executor.map(daily_average_one_day, day_items))
    return to_result_frame(results)


@timed
def ray_daily_average(day_items: list[tuple[pd.Timestamp, pd.DataFrame]]) -> pd.DataFrame:
    import ray

    # This starts a local Ray cluster inside the Python process.
    ray.init(ignore_reinit_error=True)

    @ray.remote
    def ray_daily_average_one_day(item: tuple[pd.Timestamp, pd.DataFrame]):
        return daily_average_one_day(item)

    futures = [ray_daily_average_one_day.remote(item) for item in day_items]
    results = ray.get(futures)
    ray.shutdown()

    return to_result_frame(results)


def main() -> None:
    df = make_panel(n_dates=80, n_symbols=100)

    # Split the DataFrame into one smaller DataFrame per day.
    day_items = list(df.groupby(level="date"))

    print(f"Number of daily tasks: {len(day_items)}")

    r0 = serial_daily_average(day_items)
    r1 = multiprocessing_daily_average(day_items)
    r2 = multithreading_daily_average(day_items)

    try:
        r3 = ray_daily_average(day_items)
        print("Ray result shape:", r3.shape)
    except Exception as exc:
        print("Ray failed. This is often due to local machine or Docker resource limits.")
        print(f"Error: {exc}")

    print("Serial result shape:", r0.shape)
    print("Multiprocessing result shape:", r1.shape)
    print("Multithreading result shape:", r2.shape)


if __name__ == "__main__":
    main()
