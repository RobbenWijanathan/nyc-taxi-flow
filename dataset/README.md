# Dataset

| Supplied input | Rows processed |
| --- | ---: |
| `yellow_tripdata_2026/yellow_tripdata_2026-08.parquet` | 3,336,716 |
| `yellow_tripdata_2026/yellow_tripdata_2026-09.parquet` | 3,876,044 |
| `yellow_tripdata_2026/yellow_tripdata_2026-10.parquet` | 4,366,094 |
| **Total** | **11,578,854** |

`taxi_zone_lookup.csv` supplies pickup-zone names. Upload this folder and set the notebook's `DATA_DIR` to its container location.

The notebook selects the latest three consecutive monthly files. Actual raw pickup timestamps range from **2009-01-01** to **2026-11-06**, showing why filenames alone cannot establish coverage. Pickup analysis is restricted to the selected August–October 2026 months.

Streaming ETL retained **10,881,476 accepted** paid-trip rows and **697,378 rejected** rows with reasons. Invalid distance accounted for **394,650** rejections and invalid duration for **259,239**. Pickup counts use valid pickup clocks independently of later fare and drop-off checks.

Original files remain in place. Published copies and processed outputs go under `OUTPUT_DIR`. Identical trip rows are retained; checkpointing tracks consumed files. Records on every date do not establish complete vendor reporting.

Source reference — [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Results describe the supplied files, without a byte-for-byte comparison against the publisher.
