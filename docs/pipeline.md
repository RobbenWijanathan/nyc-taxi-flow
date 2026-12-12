# Pipeline decisions

## Data flow

Monthly source Parquet -> common schema -> duplicate removal -> bronze checkpoint -> quality flags -> cleaned/enriched silver Parquet -> gold summaries.

The forecast branches from bronze: valid pickup dates and mapped zones -> training-selected zones -> complete hourly grid -> historical lags and calendar features -> chronological splits -> validation selection -> held-out forecasts.

The notebook is the entry point. Small source functions implement repeated ETL/ML operations; there is no scheduler, database, web service, or separate processing framework.

## Quality policy

- Dates use `timestamp_ntz`: recorded NYC wall-clock time is preserved.
- Actual pickup year and supplied file months define analytical scope. Isolated later timestamps do not imply a complete later month.
- Deduplication compares all normalized analytical source columns, excluding provenance filename. There is no unique trip ID, so this is an explicit approximation to physical-trip deduplication.
- Paid-trip analysis keeps duration 1-180 minutes, distance 0.05-100 miles, speed <=80 mph, fare $0.01-$500, and total $0.01-$1,000. These are fixed scope limits, not population quantile estimates. Legitimate unusual trips can be excluded.
- Each rejected record receives its first failing quality reason. Counts reconcile with bronze and source totals. Bronze retains rejected observations for investigation.
- Unknown passenger counts remain null with the reported value retained. Unknown location descriptions remain visible. No invented passenger counts or fees are used.
- `total_amount` means recorded passenger charges, not profit or complete tip income.

## Forecast contract

At the start of hour t, predict the selected zone's pickup count during hour t. Features use only completed earlier pickup-count hours: t-1, t-24, t-168, the prior 24-hour average, and known calendar/zone information. Later fare and journey outcomes never select this target population.

Zones are selected using training volume only. Splits use common calendar-day boundaries across zones, with 70% training, 15% validation, and 15% test. The first week supplies lag history. The stronger of two baselines and one of two GBT depths are chosen using validation MAE. Test outcomes do not revise those decisions. The Spark indexer and regressor fit on training rows only.

Validation/test features may include earlier observations in those periods: this is rolling one-hour forecasting, not an open-loop forecast for the entire test period. A live pickup feed with prompt reporting is assumed; monthly TLC publication does not provide one. Reporting delays and corrections require separate evaluation before operational use.

Zero filling applies only within a verified period with no missing source months or days. A zone can have zero pickups in a covered hour; an absent source file cannot establish zero activity. The local wall-clock grid uses 24 bins/day and cannot distinguish repeated daylight-saving hours.

MAE, RMSE, WAPE, bias, hourly errors, and zone errors are reported. Tree split importance is descriptive and can be shared by correlated features. It does not prove causality or effects of interventions.

## Reproducibility and cost

Input SHA-256 hashes, configuration, library versions, split dates, zone IDs, and selection metrics are recorded in `reports/metrics.json`. Spark casts files separately to handle optional monthly columns. Parquet checkpoints prevent repeated raw-data union/deduplication. Only small aggregated summaries reach Python for plotting; the complete trip table never does. Model fitting uses the much smaller hourly zone table, with two shallow tree candidates rather than a large search.

Generated data/models/forecasts stay local and ignored. The notebook and compact reports are versioned so portfolio readers can inspect real output without running the full dataset.
