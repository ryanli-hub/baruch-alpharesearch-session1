"""
Create simple scheduled jobs that depend on one another.

The exercise asks:
- install a scheduler
- create a set of simple jobs that depend on completion of one another

For beginner use, this script uses APScheduler.
In production, trading teams may use cron, Airflow, Dagster, or internal schedulers.
"""

from __future__ import annotations

import time
from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "outputs" / "scheduler"
OUT.mkdir(parents=True, exist_ok=True)


def job_1_download_data() -> None:
    """
    Simulate downloading data.
    """
    (OUT / "step1_data.txt").write_text("fake market data\n", encoding="utf-8")
    print("job_1 finished: created step1_data.txt")


def job_2_clean_data() -> None:
    """
    Simulate cleaning data.
    This job depends on job_1 because it needs step1_data.txt.
    """
    input_path = OUT / "step1_data.txt"
    if not input_path.exists():
        print("job_2 skipped: step1_data.txt does not exist yet")
        return

    text = input_path.read_text(encoding="utf-8").upper()
    (OUT / "step2_cleaned.txt").write_text(text, encoding="utf-8")
    print("job_2 finished: created step2_cleaned.txt")


def job_3_make_report() -> None:
    """
    Simulate creating a report.
    This job depends on job_2 because it needs step2_cleaned.txt.
    """
    input_path = OUT / "step2_cleaned.txt"
    if not input_path.exists():
        print("job_3 skipped: step2_cleaned.txt does not exist yet")
        return

    text = input_path.read_text(encoding="utf-8")
    report = f"Report generated from cleaned data:\n{text}"
    (OUT / "step3_report.txt").write_text(report, encoding="utf-8")
    print("job_3 finished: created step3_report.txt")


def main() -> None:
    scheduler = BackgroundScheduler()

    # To demonstrate dependencies clearly, schedule them a few seconds apart.
    scheduler.add_job(job_1_download_data, "interval", seconds=5, id="job_1")
    scheduler.add_job(job_2_clean_data, "interval", seconds=7, id="job_2")
    scheduler.add_job(job_3_make_report, "interval", seconds=9, id="job_3")

    scheduler.start()
    print("Scheduler started. Let it run for about 25 seconds...")

    try:
        time.sleep(25)
    finally:
        scheduler.shutdown()
        print(f"Scheduler stopped. Inspect outputs in: {OUT}")


if __name__ == "__main__":
    main()
