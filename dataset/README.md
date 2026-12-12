# Source dataset

These existing input files are intentionally versioned with the project. Preserve
them as source inputs; write processed results to `data/`.

| Files | Purpose | Present in this checkout |
| --- | --- | --- |
| `yellow_tripdata_2026/yellow_tripdata_2026-??.parquet` | Monthly Yellow Taxi trips | January-October 2026, 10 files |
| `taxi_zone_lookup.csv` | Taxi zone reference lookup | 1 file |
| `data_dictionary_trip_records_yellow.pdf` | Yellow Taxi field reference | 1 file |

Inventory checked on **2026-12-12**. November and December files are absent;
this is not a complete twelve-month dataset. The notebook audits actual pickup
years and covered months with Spark, rather than trusting the filenames.

The supplied files contain a small number of older-year timestamps and records
spilling into adjacent months. The pipeline excludes older pickup years and
unloaded months from analysis. It retains within-coverage month corrections.
`request_source` appears from June onwards; earlier files receive a null column
when schemas are combined. NYC wall-clock timestamps are preserved as
`timestamp_ntz`.

Official source reference: [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
The local files were already supplied in the repository. The pipeline does not
download, replace, or change them, and no byte-for-byte comparison against the
publisher is claimed. SHA-256 hashes for the monthly files and lookup are recorded
in `reports/metrics.json`. TLC publishes monthly Parquet files, typically with a
two-month delay.

When later adding monthly files, retain the naming convention and verify the
actual pickup timestamps, schema, source, and file size. The directory name alone
does not establish the data year. Document any revisions here.

Only the listed input types are allowed under `dataset/` by `.gitignore`.
Do not save cleaned data, feature tables, or model output in this directory.
