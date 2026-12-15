# NYC Taxi Flow

One [PySpark notebook](notebooks/nyc_yellow_taxi_2026.ipynb) for streaming ETL and hourly pickup prediction using **August–October 2026** Yellow Taxi records.

## Run in JupyterLab

1. Upload the notebook and `dataset/` folder into your container.
2. Set `DATA_DIR` and `OUTPUT_DIR` in the first code cell to your container paths.
3. Choose **Run → Run All Cells**, then save the notebook.

The run used Spark 4.2.0, Python 3.13.16, and Java 21. Required libraries are already installed in the inspected container. See [requirements.txt](requirements.txt).

## Pipeline

```text
Three monthly files → incremental streaming ETL → Parquet
→ hourly summaries → Spark ML → baseline comparison
```

Files arrive through atomic rename. Structured Streaming validates and cleans trips, joins pickup zones, and writes Parquet with quality reasons. Checkpoints track completed files.

After replay, train on August–September and test on October. Five training-selected zones and calendar features feed a 15-tree gradient boosted regressor. The baseline uses training means by zone, hour, and weekday/weekend. Preprocessing fits on training data only.

## Executed results

Nine code cells completed. Three micro-batches processed **11,578,854 records**: **10,881,476 accepted** and **697,378 rejected**. Invalid distance and duration caused most rejections.

| October test | MAE | RMSE | WAPE |
| --- | ---: | ---: | ---: |
| Training-mean baseline | 51.68 | 75.70 | 23.16% |
| Gradient boosted model | 63.80 | 87.26 | 28.59% |

MAE and RMSE measure pickups per zone-hour. Model MAE was **23.45% higher** than baseline MAE, so the baseline performed better.

Upper East Side South led observed pickups with **504,013**. Accepted trips averaged **3.70 miles** and **18.4 minutes**. Tables and plots are saved in the notebook.

## Outputs and limits

`OUTPUT_DIR` stores replay files, checkpoints, records, settings, and the model. Keep it to resume unchanged ingestion; use a fresh folder after input or ETL changes. Export outputs before removing the container. Restart recovery has not been separately tested.

Duplicate trips can remain. Three months, five zones, and one holdout limit generalization. Pickup counts describe observed activity. See the [dataset notes](dataset/README.md).
