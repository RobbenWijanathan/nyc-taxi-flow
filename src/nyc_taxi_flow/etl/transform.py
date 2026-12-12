"""Clean accepted trips and add useful time, distance, and location features."""

from pyspark.sql import functions as F


def clean_trips(flagged, zones):
    trips = flagged.filter(F.col("quality_reason") == "accepted").drop("quality_reason")
    known_passengers = (
        F.col("passenger_count").between(1, 6)
        & (F.col("passenger_count") == F.floor("passenger_count"))
    )
    trips = (
        trips.withColumn("passenger_count_reported", F.col("passenger_count"))
        .withColumn("passenger_count", F.when(known_passengers, F.col("passenger_count").cast("int")))
        .withColumn("pickup_date", F.to_date("pickup_at"))
        .withColumn("trip_month", F.date_format("pickup_at", "yyyy-MM"))
        .withColumn("pickup_hour", F.hour("pickup_at"))
        .withColumn("weekday", F.weekday("pickup_at"))
        .withColumn("is_weekend", F.col("weekday") >= 5)
        .withColumn(
            "distance_band",
            F.when(F.col("trip_distance") < 1, "1: <1 mile")
            .when(F.col("trip_distance") < 3, "2: 1-3 miles")
            .when(F.col("trip_distance") < 5, "3: 3-5 miles")
            .when(F.col("trip_distance") < 10, "4: 5-10 miles")
            .otherwise("5: 10+ miles"),
        )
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
