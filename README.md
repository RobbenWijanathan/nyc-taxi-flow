# NYC Taxi Flow: PySpark ETL and demand forecasting

A complete notebook project using the available **2026 NYC Yellow Taxi Trip Records**. PySpark performs all data processing, aggregation, and machine learning. Matplotlib renders small Spark summaries; pandas and scikit-learn are not used.

Start with [the executed notebook](notebooks/nyc_yellow_taxi_2026.ipynb), [computed findings](reports/findings.md), or [run metrics and input hashes](reports/metrics.json).

## What the project does

1. Reads every local monthly Parquet file and normalizes schema differences.
2. Audits actual pickup years, removes identical analytical records, and saves a bronze checkpoint.
3. Applies explicit quality rules, preserves unknown passenger counts as null, joins taxi zones, and saves cleaned Parquet partitioned by month.
4. Explores daily/monthly demand, weekday-hour patterns, comparable-distance travel times, recorded charges, and geographical concentration.
5. Forecasts next-hour pickup counts in 20 zones selected from training data. Chronological train/validation/test periods compare gradient-boosted trees with previous-hour and previous-week baselines.
6. Saves forecasts, a reusable Spark ML pipeline, five figures, and conclusions generated from computed results.

Demand counts are built before fare/duration cleaning, so future journey outcomes do not select the forecast target. Evaluation rolls forward one hour at a time using earlier observed counts; it is not a multi-day forecast made at the test-period boundary.

## Run

Use **Python 3.11-3.14** and a **full JDK 17 or 21** with `JAVA_HOME` configured. The full run is verified with Python 3.12, JDK 21, and Spark 4.3.0 on Ubuntu in WSL2. On Windows, WSL2 avoids native Hadoop filesystem setup. Allow several GB of output/scratch storage; runtime depends on CPU and filesystem speed.

From the repository root in Linux/WSL2:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
python -m nyc_taxi_flow.pipeline
```

The command executes the notebook top to bottom and saves its tables, figures, metrics, and conclusions in place. Alternatively, open it in VS Code/Jupyter with the environment's Python kernel. To change defaults, copy `configs/project.example.toml` to `configs/project.local.toml`; the notebook merges local values by section. Generated output paths must stay under this repository's `data/`, `artifacts/`, or `reports/` folders.

Completed ETL checkpoints are reused when input hashes, ETL code, cleaning rules, output paths, and Spark version match the checkpoint manifest. Counts are checked again. Set `reuse_checkpoints = false` in the local `[project]` section to rebuild them; training and evaluation run each time.

The prepared environment for this workspace remains in `.venv-linux/`. From an Ubuntu-24.04 terminal in this repository, rerun it with:

```bash
export JAVA_HOME="$(cat .cache/java_home.txt)"
PYTHONPATH=src .venv-linux/bin/python -m nyc_taxi_flow.pipeline
```

Those environment/runtime paths are local and ignored by Git; use the setup above for a fresh clone.

## Results and interpretation

![Taxi demand over time](reports/figures/01_demand_over_time.png)

[The findings report](reports/findings.md) contains the actual counts, most interesting patterns, held-out model performance, and limitations. `total_amount` is the recorded passenger charge, includes taxes/fees and recorded tips, and omits cash tips. It is not driver income. Pickup records measure served activity, not unmet passenger demand.

The supplied filenames cover **January-October**, not the entire year. Timestamps are independently audited; older-year records and spillover into unloaded months are excluded. See [dataset notes](dataset/README.md) and [pipeline decisions](docs/pipeline.md).

## Files and Git policy

| Location | Contents | In Git |
| --- | --- | --- |
| `dataset/` | Original monthly Parquet, zone lookup, field dictionary | Yes |
| `notebooks/` | Executed analysis with outputs | Yes |
| `src/nyc_taxi_flow/` | Small, readable ETL and ML functions; notebook runner | Yes |
| `configs/`, `tests/`, `docs/` | Defaults, focused tests, methodology | Yes |
| `reports/` | Compact computed findings, metrics, and figures | Yes |
| `data/` | Bronze/silver/gold Parquet and hourly features | Placeholders only |
| `artifacts/` | Trained Spark model and held-out predictions | Placeholders only |
| Virtual environments, local settings, caches, logs | Machine-specific or generated files | No |

The source dataset is retained in ordinary Git. Existing monthly files are below GitHub's 100 MiB file limit; configure Git LFS before adding a future file above that limit. No raw data is modified, no external service is required, and running the pipeline does not commit or push anything.

## Verification

```bash
python -m unittest discover -s tests -v
```

Tests use tiny Spark fixtures to check rejection reasons, unknown values, Parquet round trips, zero-count hours, and leakage-safe lags. The notebook additionally checks row reconciliation, source-day coverage, time boundaries, and saved-model prediction equivalence. See [test notes](tests/README.md).
