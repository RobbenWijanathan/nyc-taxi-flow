# Supplied dataset

The repository retains **August, September, and October 2026**, the three months used by this project. The notebook selects the latest three monthly files present, by filename.

Upload these inputs in JupyterLab with this layout:

```text
dataset/
  taxi_zone_lookup.csv
  yellow_tripdata_2026/
    yellow_tripdata_2026-08.parquet
    yellow_tripdata_2026-09.parquet
    yellow_tripdata_2026-10.parquet
```

Set `DATA_DIR` to that folder inside the container. If you supply newer monthly files, the notebook selects the latest three and prints their months. It checks that they are consecutive and that the needed Parquet field types agree.

Streaming ETL checks actual pickup timestamps against the selected months. Invalid clocks and implausible paid trips receive rejection reasons. Valid pickup counts remain independent of later fares and drop-offs. Original files stay in place; arriving copies and processed Parquet go under `OUTPUT_DIR`.

Some supplied records have timestamps outside the filename coverage. The notebook reports actual ranges and limits analysis to the selected months. Identical source rows are retained in this smaller version, while checkpointing prevents reprocessing already consumed files.

Official reference — [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
