# Planned pipeline

This document describes boundaries for future implementation. Every Python
module is currently a documentation placeholder; no stage is executable.

| Stage | Future location | Intended responsibility |
| --- | --- | --- |
| Spark setup | `src/nyc_taxi_flow/spark.py` | Configure SparkSession and NYC session timezone |
| Orchestration | `src/nyc_taxi_flow/pipeline.py` | Read configuration and coordinate batch stages |
| Extract | `src/nyc_taxi_flow/etl/extract.py` | Read source Parquet and zone CSV with PySpark |
| Quality | `src/nyc_taxi_flow/etl/quality.py` | Validate schemas, dates, nulls, ranges, and references |
| Transform | `src/nyc_taxi_flow/etl/transform.py` | Clean trips, join zones, and derive flow aggregates |
| Load | `src/nyc_taxi_flow/etl/load.py` | Persist bronze, silver, and gold Parquet outputs |
| Features | `src/nyc_taxi_flow/ml/features.py` | Prepare features using Spark DataFrames and `pyspark.ml` |
| Train | `src/nyc_taxi_flow/ml/train.py` | Fit a selected `pyspark.ml` pipeline |
| Evaluate | `src/nyc_taxi_flow/ml/evaluate.py` | Evaluate on held-out data with Spark evaluators |
| Predict | `src/nyc_taxi_flow/ml/predict.py` | Apply a saved Spark model and persist predictions |

## Storage boundaries

- `dataset/`: versioned original inputs and reference documents.
- `data/bronze/`: generated ingested data.
- `data/silver/`: generated validated, cleaned, enriched trips.
- `data/gold/`: generated aggregates for taxi flow analysis.
- `data/features/`: generated model-ready datasets.
- `artifacts/models/`, `artifacts/metrics/`, `artifacts/predictions/`: generated ML output.

All generated contents are ignored by Git. The example TOML records these paths
without creating a loader or committing to a partition scheme.

## Decisions for development

- Validate actual source years, timestamp coverage, and schemas before processing.
- Define data quality rules, rejected-record handling, and duplicate criteria.
- Decide the flow aggregation grain, partition keys, and repeat-run write behavior.
- Choose a prediction target, features available at prediction time, and baseline.
- Use chronological training/validation/test windows for time-dependent targets;
  prevent future information from entering training features.
- Choose Spark ML estimators and metrics after the task is defined.
- Add focused tests as behavior is implemented, including tiny Spark fixtures.

Use PySpark DataFrame / Spark SQL APIs for ETL and `pyspark.ml` for modeling.
There is no pandas, scikit-learn, external scheduler, or serving layer planned in
this scaffold.
