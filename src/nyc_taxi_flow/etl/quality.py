"""Label rejected records with one reason, so the audit reconciles exactly."""

from pyspark.sql import functions as F


def flag_trip_quality(trips, year, rules, months):
    duration = F.expr("timestampdiff(SECOND, pickup_at, dropoff_at)") / 60.0
    trips = trips.withColumn("duration_minutes", duration)
    trips = trips.withColumn(
        "speed_mph",
        F.when(F.col("duration_minutes") > 0, F.col("trip_distance") * 60 / F.col("duration_minutes")),
    )
    valid_duration = F.col("duration_minutes").between(rules["min_minutes"], rules["max_minutes"])
    valid_distance = F.col("trip_distance").between(rules["min_miles"], rules["max_miles"])
    valid_charge = (
        F.col("fare_amount").between(0.01, rules["max_fare"])
        & F.col("total_amount").between(0.01, rules["max_total"])
    )
    reason = (
        F.when(F.col("pickup_at").isNull() | F.col("dropoff_at").isNull(), "missing_timestamp")
        .when(F.year("pickup_at") != year, "outside_target_year")
        .when(~F.date_format("pickup_at", "yyyy-MM").isin(months), "outside_loaded_months")
        .when(~F.coalesce(valid_duration, F.lit(False)), "invalid_duration")
        .when(~F.coalesce(valid_distance, F.lit(False)) | F.isnan("trip_distance"), "invalid_distance")
        .when(F.col("speed_mph") > rules["max_speed_mph"], "implausible_speed")
        .when(~F.coalesce(valid_charge, F.lit(False)) | F.isnan("fare_amount") | F.isnan("total_amount"), "invalid_charge")
        .otherwise("accepted")
    )
    return trips.withColumn("quality_reason", reason)
