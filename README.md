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

The stream processed **11,578,854 records** in three micro-batches: **10,881,476 accepted** and **697,378 rejected**. Invalid distance and duration caused most rejections.

| October test | MAE | RMSE | WAPE |
| --- | ---: | ---: | ---: |
| Training-mean baseline | 51.68 | 75.70 | 23.16% |
| Gradient boosted model | 63.80 | 87.26 | 28.59% |

MAE and RMSE measure pickups per zone-hour. Model MAE was **23.45% higher** than baseline MAE, so the baseline performed better.

Upper East Side South led observed pickups with **504,013**. Accepted trips averaged **3.70 miles** and **18.4 minutes**. Tables and plots are saved in the notebook.

## Presentation figures

Nine 220 dpi PNGs are saved in [reports/figures](reports/figures). Each notebook analysis includes a question, Spark calculation, interpretation, period, and population. Eight figures describe historical August–October records after replay; one evaluates October forecasts. The geographic analyses use the supplied local `dataset/taxi_zones.geojson` and the borough lookup.

Mean daily pickups rose **30.9%** from August to October. Thursday at **18:00** was the busiest average weekday-hour. Trips of 10+ miles accounted for **8.0% of accepted trips** and **21.3% of recorded charges**.

Manhattan accounted for **87.4% of NYC-mapped pickups**. Brooklyn's mean daily pickups were **107.1% higher on weekends** than weekdays, while Manhattan changed by **+0.3%**. These comparisons use observed records and adjust for the number of dates.

| Figure | Question |
| --- | --- |
| [Daily activity](reports/figures/01_daily_activity.png) | How does activity change across months? |
| [Weekday and hour](reports/figures/02_weekday_hour_activity.png) | Which weekday-hour combinations are busiest? |
| [Pickup hotspots](reports/figures/03_pickup_hotspots.png) | Where are pickups concentrated? |
| [Airport trips](reports/figures/04_airport_trip_mix.png) | How do airport distances and charges differ? |
| [Distance and charges](reports/figures/05_distance_charge_shares.png) | How much do long trips contribute to charges? |
| [Duration by hour](reports/figures/06_duration_by_hour.png) | How does duration vary for similar-distance trips? |
| [Forecast diagnostics](reports/figures/07_forecast_diagnostics.png) | When does the model miss observed activity? |
| [NYC pickup map](reports/figures/08_nyc_pickup_map.png) | How are pickups distributed across zones and boroughs? |
| [Borough weekend shift](reports/figures/09_borough_weekend_shift.png) | Which boroughs gain or lose weekend activity per date? |

## Outputs and limits

`OUTPUT_DIR` stores replay files, checkpoints, records, settings, and the model. `FIGURE_DIR` stores slide figures alongside the uploaded project. Keep outputs to resume unchanged ingestion; use a fresh folder after input or ETL changes. Export outputs before removing the container.

All **17 code cells** completed in the existing container using its saved stream checkpoint. Original cleaning totals and model scores were preserved. Geographic charts cover the five NYC boroughs and report excluded pickup records separately. Map colors show counts on a log scale; they do not measure pickup density or unmet demand.

Duplicate trips can remain. Three months, five zones, and one holdout limit generalization. Pickup counts describe observed activity. See the [dataset notes](dataset/README.md).
