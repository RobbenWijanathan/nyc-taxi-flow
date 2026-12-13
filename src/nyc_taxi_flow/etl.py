"""Load, validate, and clean the taxi records with Spark."""

import os
import sys
from pyspark.sql import SparkSession, functions as F


def start_spark(master="local[2]", memory="2g", partitions=16):
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    spark = (
        SparkSession.builder.master(master)
        .appName("nyc-taxi-flow")
        .config("spark.driver.memory", memory)
        .config("spark.sql.shuffle.partitions", partitions)
        .config("spark.sql.files.maxPartitionBytes", 32 * 1024 * 1024)
        .config("spark.sql.session.timeZone", "America/New_York")
        .config("spark.ui.enabled", "false")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def read_trips(spark, files):
    names = {
        "vendorid": "vendor_id",
        "tpep_pickup_datetime": "pickup_at",
        "tpep_dropoff_datetime": "dropoff_at",
        "ratecodeid": "ratecode_id",
        "pulocationid": "pickup_location_id",
        "dolocationid": "dropoff_location_id",
    }
    numbers = """passenger_count trip_distance fare_amount extra mta_tax tip_amount tolls_amount
                 improvement_surcharge total_amount congestion_surcharge airport_fee cbd_congestion_fee""".split()
    types = dict.fromkeys(numbers, "double")
    types.update(
        dict.fromkeys("vendor_id ratecode_id pickup_location_id dropoff_location_id payment_type".split(), "int")
    )
    types.update(dict.fromkeys(["pickup_at", "dropoff_at"], "timestamp_ntz"))
    types.update(dict.fromkeys(["store_and_fwd_flag", "request_source"], "string"))
    required = {
        "pickup_at",
        "dropoff_at",
        "trip_distance",
        "pickup_location_id",
        "dropoff_location_id",
        "fare_amount",
        "total_amount",
    }
    frames = []
    for file in files:
        frame = spark.read.parquet(str(file.resolve()))
        frame = frame.toDF(*[name.lower() for name in frame.columns]).withColumnsRenamed(names)
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(f"{file.name}: missing {sorted(missing)}")
        columns = [
            (F.col(name) if name in frame.columns else F.lit(None)).cast(dtype).alias(name)
            for name, dtype in types.items()
        ]
        frames.append(frame.select(*columns).withColumn("source_file", F.lit(file.name)))
    if not frames:
        raise FileNotFoundError("No monthly Yellow Taxi files found.")
    combined = frames[0]
    for frame in frames[1:]:
        combined = combined.unionByName(frame)
    return combined


def read_zones(spark, path):
    zones = (
        spark.read.option("header", True)
        .schema("LocationID INT, Borough STRING, Zone STRING, service_zone STRING")
        .csv(str(path))
    )
    check = zones.agg(F.count("*").alias("rows"), F.countDistinct("LocationID").alias("ids")).first()
    if not check.rows or check.rows != check.ids:
        raise ValueError("Zone IDs must be unique and non-null.")
    return zones


def flag_trip_quality(trips, year, months):
    duration = F.expr("timestampdiff(SECOND, pickup_at, dropoff_at)") / 60.0
    trips = trips.withColumn("duration_minutes", duration)
    trips = trips.withColumn(
        "speed_mph",
        F.when(
            F.col("duration_minutes") > 0,
            F.col("trip_distance") * 60 / F.col("duration_minutes"),
        ),
    )
    valid_duration = F.col("duration_minutes").between(1, 180)
    valid_distance = F.col("trip_distance").between(0.05, 100)
    valid_charge = F.col("fare_amount").between(0.01, 500) & F.col("total_amount").between(0.01, 1000)
    reason = (
        F.when(
            F.col("pickup_at").isNull() | F.col("dropoff_at").isNull(),
            "missing_timestamp",
        )
        .when(F.year("pickup_at") != year, "outside_target_year")
        .when(~F.date_format("pickup_at", "yyyy-MM").isin(months), "outside_loaded_months")
        .when(~F.coalesce(valid_duration, F.lit(False)), "invalid_duration")
        .when(
            ~F.coalesce(valid_distance, F.lit(False)) | F.isnan("trip_distance"),
            "invalid_distance",
        )
        .when(F.col("speed_mph") > 80, "implausible_speed")
        .when(
            ~F.coalesce(valid_charge, F.lit(False)) | F.isnan("fare_amount") | F.isnan("total_amount"),
            "invalid_charge",
        )
        .otherwise("accepted")
    )
    return trips.withColumn("quality_reason", reason)


def clean_trips(flagged, zones):
    trips = flagged.filter(F.col("quality_reason") == "accepted").drop("quality_reason")
    known_passengers = F.col("passenger_count").between(1, 6) & (F.col("passenger_count") == F.floor("passenger_count"))
    trips = trips.withColumns(
        {
            "passenger_count_reported": F.col("passenger_count"),
            "passenger_count": F.when(known_passengers, F.col("passenger_count").cast("int")),
            "pickup_date": F.to_date("pickup_at"),
            "trip_month": F.date_format("pickup_at", "yyyy-MM"),
            "pickup_hour": F.hour("pickup_at"),
            "is_weekend": F.weekday("pickup_at") >= 5,
            "distance_band": F.when(F.col("trip_distance") < 1, "1: <1 mile")
            .when(F.col("trip_distance") < 3, "2: 1-3 miles")
            .when(F.col("trip_distance") < 5, "3: 3-5 miles")
            .when(F.col("trip_distance") < 10, "4: 5-10 miles")
            .otherwise("5: 10+ miles"),
        }
    )
    for prefix in ("pickup", "dropoff"):
        lookup = zones.select(
            F.col("LocationID").alias(f"{prefix}_location_id"),
            F.col("Borough").alias(f"{prefix}_borough"),
            F.col("Zone").alias(f"{prefix}_zone"),
        )
        trips = trips.join(F.broadcast(lookup), f"{prefix}_location_id", "left").fillna(
            {f"{prefix}_borough": "Unknown", f"{prefix}_zone": "Unknown"}
        )
    return trips
