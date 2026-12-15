# NYC Taxi Flow

One [PySpark Jupyter notebook](notebooks/nyc_yellow_taxi_2026.ipynb) for **streaming ETL and machine learning using three months of taxi records**.

The repository contains **August–October 2026**. The notebook automatically selects the latest three uploaded monthly files.

## Run in JupyterLab

1. Upload the notebook, the three monthly Parquet files, and `taxi_zone_lookup.csv`. Keep the original `dataset/yellow_tripdata_2026/` folder structure.
2. Set `DATA_DIR` in the first code cell to the dataset folder inside your container.
3. Select **Run → Run All Cells**.

The default output folder, `/home/jovyan/nyc_taxi_stream`, uses the container filesystem. Keep that folder to resume processing. Download any outputs needed before removing the container.

## Workflow

```text
Three monthly files → publish one at a time → readStream
→ validation, cleaning, zone join → one Parquet output
→ hourly summaries → Spark ML → baseline comparison
```

The query runs while files arrive. Each complete file is copied outside the incoming directory, then atomically renamed into it. `maxFilesPerTrigger=1` bounds ingestion. The native Parquet sink and checkpoint track completed files and resume unchanged runs. Accepted and rejected records share one output, with a `quality` column identifying each outcome.

After replay, Spark builds an hourly table for five zones chosen from training data. The first two months train a small 15-tree gradient boosted regressor. The third month tests it against a training-mean baseline. Calendar features are known before the target hour. Learned preprocessing fits on training data only. Results, quality counts, plots, MAE, RMSE, and WAPE appear directly in the notebook.

This is a historical file-arrival simulation. ETL uses Structured Streaming; analysis and ML run after the finite replay. The stream has no aggregation state, so it needs no event-time watermark. Records with the same trip under different filenames can remain duplicated. File retries use checkpoint recovery. Use a new output folder when changing code, selected months, or input files.

One stream output replaces the previous multiple full-data writes and month repartition. Three monthly files still contain millions of rows, so runtime depends on the container's CPU and storage.

## Environment and verification

The inspected `dmo-notebook` container has Spark 4.2, Java 21, Matplotlib, NumPy, and SciPy. The notebook adds the bundled Spark paths to the kernel automatically. No additional packages are required in that container. `requirements.txt` records its versions for reference.

The delivered notebook is unexecuted. Static checks cover notebook format and Python syntax. Streaming execution, runtime, and model results are left for your local run.

## Repository files

```text
README.md
requirements.txt
notebooks/nyc_yellow_taxi_2026.ipynb
dataset/
  README.md
  taxi_zone_lookup.csv
  yellow_tripdata_2026/
    yellow_tripdata_2026-08.parquet
    yellow_tripdata_2026-09.parquet
    yellow_tripdata_2026-10.parquet
```
