# NYC Taxi Flow

A compact PySpark project for the available **2026 NYC Yellow Taxi records**.

- [Executed notebook](notebooks/nyc_yellow_taxi_2026.ipynb)
- [Project report (PDF)](reports/report.pdf) and [Typst source](reports/report.typ)
- [Computed results and input hashes](reports/metrics.json)

The notebook loads all local monthly files, checks and cleans trips, saves partitioned Parquet, explores taxi activity, and forecasts hourly pickups in busy zones. All record processing and machine learning use PySpark. Matplotlib draws small summaries; Typst builds the report from the same results JSON.

## Run

Use Python 3.11-3.14, a full JDK 17/21 with `JAVA_HOME` set, and several GB of free scratch space. Linux or WSL2 is recommended on Windows.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
python -m nyc_taxi_flow.pipeline
```

This runs the notebook and rebuilds its PDF. You can also open the notebook with the same Python kernel and run all cells. Its first code cell contains the few editable settings. Set `rebuild = True` for a fresh ETL run; otherwise, matching input hashes, ETL code, and Spark version allow checkpoint reuse. Model training and evaluation always run.

The prepared environment in this workspace can be used from an Ubuntu-24.04 terminal:

```bash
export JAVA_HOME="$(cat .cache/java_home.txt)"
PYTHONPATH=src .venv-linux/bin/python -m nyc_taxi_flow.pipeline
```

To rebuild only the PDF with a Typst CLI:

```bash
typst compile --root . reports/report.typ reports/report.pdf
```

## Project files

| Location | Purpose |
| --- | --- |
| `notebooks/` | Main workflow, explanations, figures, and conclusions |
| `src/nyc_taxi_flow/etl.py` | Loading, validation, cleaning, and zone joins |
| `src/nyc_taxi_flow/forecast.py` | Historical features, Spark ML, and evaluation |
| `src/nyc_taxi_flow/pipeline.py` | Notebook runner |
| `tests/` | Small Spark fixtures for schemas, cleaning, storage, and leakage checks |
| `reports/` | Typst/PDF report, figures, and computed results |
| `dataset/` | Original inputs, retained in Git |
| `data/`, `artifacts/` | Generated Parquet, models, and forecasts; ignored by Git |

## Checks and scope

```bash
python -m unittest discover -s tests -v
```

The notebook also reconciles row counts, checks source-day coverage and chronological split boundaries, and verifies predictions after reloading the saved model. The tests do not require the full dataset.

The supplied files cover **January-October**, not the full year. Pickup records are a proxy for taxi activity, not passenger totals or unmet demand. Recorded charges are not driver income. See [dataset notes](dataset/README.md) and the report for cleaning rules, model results, and limitations.

Raw files are preserved. Virtual environments, caches, Spark runtime files, generated data/models, and local settings stay out of Git. The notebook, report, figures, and source inputs are intended to be committed.
