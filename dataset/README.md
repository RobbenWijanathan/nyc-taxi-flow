# Source dataset

These existing input files are intentionally versioned with the project. Preserve
them as source inputs; write processed results to `data/`.

| Files | Purpose | Present in this checkout |
| --- | --- | --- |
| `yellow_tripdata_2026/yellow_tripdata_2026-??.parquet` | Monthly Yellow Taxi trips | January-October 2026, 10 files |
| `taxi_zone_lookup.csv` | Taxi zone reference lookup | 1 file |
| `data_dictionary_trip_records_yellow.pdf` | Yellow Taxi field reference | 1 file |

Inventory recorded on **2026-12-10**. Month and year coverage above is based on
filenames. November and December files are absent; this is not a complete
twelve-month dataset yet. File contents, timestamp coverage, and schemas have not
been validated as part of scaffolding.

Official source reference: [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
The local files were already supplied in the repository; this scaffold did not
download, replace, or verify them against the publisher. TLC publishes monthly
Parquet files, typically with a two-month delay.

When later adding monthly files, retain the naming convention and verify the
actual pickup timestamps, schema, source, and file size. The directory name alone
does not establish the data year. Document any revisions here.

Only the listed input types are allowed under `dataset/` by `.gitignore`.
Do not save cleaned data, feature tables, or model output in this directory.
