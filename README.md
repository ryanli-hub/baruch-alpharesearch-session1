# Baruch SIP Session 1 Starter

This repository is a beginner-friendly solution skeleton for Alexei Smirnov's Session 1 suggested exercises.

## What this repo demonstrates

1. Docker + Miniconda environment
2. GitHub-ready project structure
3. A `contexttimer` timing decorator
4. pandas MultiIndex benchmarking
5. Binary storage with Parquet
6. Parallelization with multiprocessing, multithreading, and Ray
7. Simple scheduled jobs with dependencies

## Project structure

```text
baruch_sip_session1_starter/
├── Dockerfile
├── environment.yml
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── timing_utils.py
│   └── data_utils.py
├── scripts/
│   ├── 01_benchmark_pandas.py
│   ├── 02_store_binary.py
│   ├── 03_parallelization.py
│   └── 04_scheduler.py
├── data/
└── outputs/
```

## Run locally with conda

```bash
conda env create -f environment.yml
conda activate sip-session1
python scripts/01_benchmark_pandas.py
python scripts/02_store_binary.py
python scripts/03_parallelization.py
python scripts/04_scheduler.py
```

## Run with Docker

```bash
docker build -t sip-session1 .
docker run --rm -it -v "$PWD/outputs:/app/outputs" sip-session1 bash
python scripts/01_benchmark_pandas.py
python scripts/02_store_binary.py
python scripts/03_parallelization.py
python scripts/04_scheduler.py
```

## Notes

The default data size is intentionally small enough for a laptop. Increase `N_DATES` and `N_SYMBOLS` in the scripts when you want stronger benchmarks.
