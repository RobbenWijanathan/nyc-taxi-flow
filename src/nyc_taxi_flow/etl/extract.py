"""Read monthly files with consistent analytical column types."""

from pyspark.sql import functions as F


def read_trips(spark, files):
    # Cast each file before union: TLC schemas can differ between months.
    fields = {
        "VendorID": ("vendor_id", "int"),
        "tpep_pickup_datetime": ("pickup_at", "timestamp_ntz"),
        "tpep_dropoff_datetime": ("dropoff_at", "timestamp_ntz"),
        "passenger_count": ("passenger_count", "double"),
        "trip_distance": ("trip_distance", "double"),
        "RatecodeID": ("ratecode_id", "int"),
        "store_and_fwd_flag": ("store_and_fwd_flag", "string"),
        "PULocationID": ("pickup_location_id", "int"),
        "DOLocationID": ("dropoff_location_id", "int"),
        "payment_type": ("payment_type", "int"),
        "fare_amount": ("fare_amount", "double"),
        "extra": ("extra", "double"),
        "mta_tax": ("mta_tax", "double"),
        "tip_amount": ("tip_amount", "double"),
        "tolls_amount": ("tolls_amount", "double"),
        "improvement_surcharge": ("improvement_surcharge", "double"),
        "total_amount": ("total_amount", "double"),
        "congestion_surcharge": ("congestion_surcharge", "double"),
        "Airport_fee": ("airport_fee", "double"),
        "cbd_congestion_fee": ("cbd_congestion_fee", "double"),
        "request_source": ("request_source", "string"),
    }
    required = {
        "tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance",
        "PULocationID", "DOLocationID", "fare_amount", "total_amount",
    }
    frames = []
    for file in files:
        frame = spark.read.parquet(str(file.resolve()))
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(f"{file.name} is missing columns: {sorted(missing)}")
        columns = {name.lower(): name for name in frame.columns}
        expressions = []
        for source, (name, dtype) in fields.items():
            source = columns.get(source.lower())
            value = F.col(source) if source else F.lit(None)
            expressions.append(value.cast(dtype).alias(name))
        frames.append(frame.select(*expressions).withColumn("source_file", F.lit(file.name)))
    if not frames:
        raise FileNotFoundError("No monthly Yellow Taxi Parquet files found.")
    combined = frames[0]
    for frame in frames[1:]:
        combined = combined.unionByName(frame)
    return combined


def read_zones(spark, path):
    zones = spark.read.option("header", True).schema(
        "LocationID INT, Borough STRING, Zone STRING, service_zone STRING"
    ).csv(str(path))
    if zones.filter("LocationID IS NULL").count() or zones.count() != zones.select("LocationID").distinct().count():
        raise ValueError("The zone lookup must have unique, non-null location IDs.")
    return zones
