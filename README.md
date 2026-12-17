# NYC Taxi Flow

The main [PySpark notebook](notebooks/nyc_yellow_taxi_2026.ipynb) covers streaming ETL, historical analysis, and hourly pickup prediction using **August–October 2026** Yellow Taxi records.

The [side-training notebook](notebooks/side_training.ipynb) fits gradient boosted trees for different zone groups, tree counts and depths. It runs independently with the same dataset.

## Run in JupyterLab

1. Upload `notebooks/nyc_yellow_taxi_2026.ipynb` and the complete `dataset/` folder into your JupyterLab container.
2. Set `DATA_DIR` and `OUTPUT_DIR` in the notebook's first code cell to absolute paths inside the container. Keep outputs outside the dataset folder.
3. Choose **Run → Run All Cells**, then save the notebook.

The inspected container provides Spark 4.2.0, Python 3.13.16, Java 21, and the libraries listed in [requirements.txt](requirements.txt). The notebook uses its bundled Spark installation. No downloads, separate scripts, or host terminal commands are needed.

## Workflow

```text
Three supplied Parquet files → local file replay → Structured Streaming ETL
→ checkpointed Parquet records → historical EDA → Spark ML evaluation
```

Complete monthly files are published by atomic rename, one file per micro-batch. Spark validates trips, derives duration, joins pickup-zone names, and retains both accepted and rejected rows with quality reasons. This is a simulation using historical records, with streaming ingestion and ETL. EDA and model training run in batch after replay.

The model predicts hourly pickups in five zones chosen using training data. August–September train a 15-tree gradient boosted regressor; October is the chronological test set. Features use zone and calendar information. Learned preprocessing and the zone/hour/weekend mean baseline fit only on training data.

## Saved results

| Records | Count |
| --- | ---: |
| Input | 11,578,854 |
| Accepted paid trips | 10,881,476 |
| Rejected, retained with reasons | 697,378 |

| October test | MAE | RMSE | WAPE |
| --- | ---: | ---: | ---: |
| Training-mean baseline | 51.68 | 75.70 | 23.16% |
| Gradient boosted model | 63.80 | 87.26 | 28.59% |

MAE and RMSE measure pickups per zone-hour. The baseline performed better: model MAE was **23.45% higher**.

Mean daily pickups rose **30.9%** from August to October. Manhattan accounted for **87.4%** of NYC-mapped pickups. Trips of 10+ miles represented **8.0%** of accepted trips and **21.3%** of recorded charges. The notebook contains the calculations, interpretations, and nine analysis figures.

## Repository

```text
dataset/                     Original Parquet files, zone lookup, boundaries, data notes
notebooks/
  nyc_yellow_taxi_2026.ipynb   Complete pipeline and saved outputs
reports/
  figures/                   Nine notebook figures and two slide crops
  maps/                      Presentation map, editable SVG, and aggregate counts
  presentation/              Final sections 05–06 deck and presentation notes
requirements.txt             Reference Python dependency versions
```

The dataset is intentionally tracked in ordinary Git. Its three Parquet files are **56.31, 64.25, and 71.56 MiB**. They exceed GitHub's 50 MiB warning threshold but remain below its 100 MiB file limit. Push them with Git; the browser upload limit is 25 MiB. See [GitHub's limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) and the [dataset notes](dataset/README.md).

## Outputs and limitations

`OUTPUT_DIR` stores incoming files, staging, checkpoints, processed records, replay settings, and the model. `FIGURE_DIR` stores PNGs under `reports/figures/`. Runtime outputs, environments, credentials, caches, and presentation build files are ignored; selected figures and final presentation assets are retained.

Rerun with unchanged inputs, settings, and `OUTPUT_DIR` to resume ingestion. Use a fresh output folder after input or ETL changes. Export runtime outputs before removing the container. File checkpoints prevent repeated ingestion of the same published file; identical trip records can still remain.

Pickup counts describe observed activity, and recorded charges are passenger payments rather than driver income. Valid pickup counts are independent of later trip-quality checks. Maps show counts, not density or unmet demand. Three months, five modeled zones, and one test month limit generalization. There are no event-time watermark aggregates or incremental model updates.

Verification in the inspected container completed all 17 code cells from fresh outputs and reproduced the saved row counts, scores, and nine figures. A checkpoint restart added no rows, and the reloaded model produced identical predictions. The repository's saved notebook and figures were not overwritten.
