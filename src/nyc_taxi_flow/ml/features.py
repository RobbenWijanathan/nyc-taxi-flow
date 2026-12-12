"""Build dense zone-hour counts and strictly historical forecast features."""

import math

from pyspark.sql import Window, functions as F

FEATURE_COLUMNS = [
    "zone_index", "lag_1", "lag_24", "lag_168", "mean_previous_24",
    "hour_sin", "hour_cos", "weekday_sin", "weekday_cos", "is_weekend",
]


def build_hourly_counts(pickups, selected_zones, start, end):
    spark = pickups.sparkSession
    hours = int((end - start).total_seconds() // 3600)
    grid = spark.range(hours).select(
        F.expr(f"timestampadd(HOUR, id, TIMESTAMP_NTZ '{start:%Y-%m-%d %H:%M:%S}')").alias("hour_at")
    ).crossJoin(selected_zones.select("pickup_location_id"))
    counts = (
        pickups.join(F.broadcast(selected_zones.select("pickup_location_id")), "pickup_location_id")
        .withColumn("hour_at", F.date_trunc("hour", "pickup_at").cast("timestamp_ntz"))
        .groupBy("pickup_location_id", "hour_at").count()
        .withColumnRenamed("count", "pickups")
    )
    return grid.join(counts, ["pickup_location_id", "hour_at"], "left").fillna({"pickups": 0})


def add_forecast_features(hourly):
    history = Window.partitionBy("pickup_location_id").orderBy("hour_at")
    frame = hourly
    for lag in (1, 24, 168):
        frame = frame.withColumn(f"lag_{lag}", F.lag("pickups", lag).over(history))
    frame = frame.withColumn("mean_previous_24", F.avg("pickups").over(history.rowsBetween(-24, -1)))
    hour = F.hour("hour_at")
    weekday = F.weekday("hour_at")
    return (
        frame.withColumn("hour_sin", F.sin(hour * 2 * math.pi / 24))
        .withColumn("hour_cos", F.cos(hour * 2 * math.pi / 24))
        .withColumn("weekday_sin", F.sin(weekday * 2 * math.pi / 7))
        .withColumn("weekday_cos", F.cos(weekday * 2 * math.pi / 7))
        .withColumn("is_weekend", (weekday >= 5).cast("double"))
        .withColumn("zone_id", F.col("pickup_location_id").cast("string"))
        .filter(F.col("lag_168").isNotNull())
    )
