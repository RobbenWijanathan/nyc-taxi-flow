# NYC Taxi Flow — geographic coverage experiment

[PySpark training](../notebooks/side_training.ipynb) · [Saved results](experiments.ipynb) · [Model capacity](capacity/README.md) · [Extended comparison](capacity-plus/README.md) · [Global and specialist models](unified/README.md)

Open the PySpark training notebook in JupyterLab to fit the coverage models and compare global and specialist forecasts. It reads the raw dataset directly. A clean run fits 28 separate pipelines and 24 ensembles, including the bin controls and the 265-location checks. The notebook exports per-zone and daily scores, fit times, node counts, eight figures and a six-page capacity report. The checked-in run reused 47 earlier fits and trained five. Reused specialist and global checkpoints include predictions and timing data only. Adjust the data and output paths in the first cell and run all cells. The saved results notebook reads the published scores and can also launch the original Docker scripts.

## Finding

For October 2026 the historical average had lower mean absolute error (MAE) in 258 of 263 named locations. The 263-zone gradient boosted tree model (GBT) did better in Corona, Highbridge, Riverdale/North Riverdale/Fieldston, Saint Michaels Cemetery/Woodside and West Concourse. All five gains were below 0.41 pickups per hour. The 263-location list includes Newark Airport. IDs 264 and 265 represent unknown and outside-NYC pickups, so use the named run for geographic reporting and the all-ID run for coverage of every valid pickup.

Each score below is **baseline / GBT**. MAE and root mean squared error (RMSE) are pickups per zone-hour. Weighted absolute percentage error (WAPE) divides summed absolute error by total recorded pickups.

| Fit | October evaluation | MAE | RMSE | WAPE |
|---|---|---:|---:|---:|
| Original five | Same five | 51.68 / 63.80 | 75.70 / 87.26 | 23.16% / 28.59% |
| 263 named | All named | 5.79 / 9.32 | 18.79 / 28.04 | 25.98% / 41.82% |
| 263 named | Original five | 51.68 / 79.85 | 75.70 / 108.40 | 23.16% / 35.78% |
| 263 named | Other 258 | 4.90 / 7.95 | 15.78 / 23.96 | 26.64% / 43.24% |
| All 265 IDs | All valid pickups | 5.76 / 9.22 | 18.72 / 27.79 | 26.01% / 41.65% |
| All 265 IDs | Original five | 51.68 / 79.59 | 75.70 / 108.43 | 23.16% / 35.66% |

Low-volume locations lower the scale of the pooled MAE. On the identical 3,720 original test rows the 263-zone model had 25.15% higher MAE than the five-zone model. The group average stays unchanged because each zone has its own means. The joint GBT shares its 15 trees across all zones. This comparison does not establish the cause of the difference or an optimal number of zones.

## Coverage and method

Read the three monthly Parquet files directly. Match the notebook's local pickup clock filter and retain valid pickups independently of later fare checks. No streaming checkpoints are used. Of 11,578,854 rows, 47 fall outside the valid pickup population. The all-ID run accounts for all 11,578,807 remaining records, including 18,877 in IDs 264 and 265.

| Fit | Aug–Sep pickups | Training rows | Oct pickups | Test rows |
|---|---:|---:|---:|---:|
| Five | 1,383,724 | 7,320 | 830,256 | 3,720 |
| Named | 7,200,261 | 385,032 | 4,359,669 | 195,672 |
| All IDs | 7,212,729 | 387,960 | 4,366,078 | 197,160 |

Use every lookup ID in scope even in hours without records. Three named IDs had no training pickups and five had no October pickups. Zero means no recorded activity. Reporting gaps and duplicates remain possible. Zone WAPE is blank for zero test volume.

The control reproduces the notebook scores to floating-point precision. All runs use the same zone, cyclical time and weekend features, seed 42, 15 trees, depth 3, clipping at zero and zone-hour-day type means. The expanded models raise maxBins from 32 to 266 to accommodate categorical zone indices including StringIndexer’s extra unknown category. The 263 and 265 fits share that setting. October is a reused historical holdout. These exploratory comparisons need a fresh period for independent confirmation.

## Outputs and rerun

Run1 contains scores.json, per-zone CSVs, fitted Spark pipelines (five, named, all), and Parquet predictions with observed counts, baseline and clipped GBT predictions. Arrays in scores.json follow MAE, RMSE, WAPE percent order. Use the same clipping rule after loading a saved pipeline. The model directories are Spark ML pipelines, not the external clipping or baseline logic.

From the project root in PowerShell, use Docker Desktop with Linux containers. Training runs without network access. The dataset mount is read-only. The local .cache folder contains the Linux NumPy dependency. On a fresh checkout first populate that cache with the following commands.

    New-Item -ItemType Directory -Force side-training/.cache
    $deps=(Resolve-Path side-training/.cache).Path
    docker run --rm --mount "type=bind,src=$deps,dst=/deps" --entrypoint python3 spark:4.2.0-python3 -m pip install --no-cache-dir --target /deps numpy==2.2.6

Use an unused run name. The verification script needs only Python's standard library.

    ./side-training/run.ps1 run2
    python side-training/verify.py side-training/run2

Original environment used Spark 4.2.0, Java 21, Python 3.10.12, image spark:4.2.0-python3 digest sha256:fe093500805bd3c4784edae4a74e6ada1ebed37cc2e32d292ffb048800eda6df.
