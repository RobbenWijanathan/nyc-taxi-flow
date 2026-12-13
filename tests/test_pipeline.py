"""Small Spark fixtures check cleaning, output integrity, and forecast timing."""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from pyspark.sql import functions as F

from nyc_taxi_flow.etl import start_spark, read_trips, flag_trip_quality, clean_trips
from nyc_taxi_flow.forecast import (
    add_forecast_features,
    build_hourly_counts,
    evaluate_forecast,
    FEATURE_COLUMNS,
)


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark = start_spark(master="local[1]", memory="1g", partitions=2)
        cls.schema = (
            "case_name STRING, pickup_at TIMESTAMP_NTZ, dropoff_at TIMESTAMP_NTZ, "
            "passenger_count DOUBLE, trip_distance DOUBLE, fare_amount DOUBLE, "
            "total_amount DOUBLE, pickup_location_id INT, dropoff_location_id INT"
        )
        cls.zones = cls.spark.createDataFrame(
            [(1, "Manhattan", "Test zone")],
            "LocationID INT, Borough STRING, Zone STRING",
        )

    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()

    def trips(self, changes):
        base = {
            "case_name": "valid",
            "pickup_at": datetime(2026, 1, 10, 10),
            "dropoff_at": datetime(2026, 1, 10, 10, 10),
            "passenger_count": 1.0,
            "trip_distance": 2.0,
            "fare_amount": 12.0,
            "total_amount": 16.0,
            "pickup_location_id": 1,
            "dropoff_location_id": 1,
        }
        return self.spark.createDataFrame([base | change for change in changes], self.schema)

    def flagged(self, frame):
        return flag_trip_quality(frame, 2026, ["2026-01"])

    def test_quality_reasons_cover_invalid_values_and_priority(self):
        frame = self.trips(
            [
                {},
                {"case_name": "old_year", "pickup_at": datetime(2009, 1, 1)},
                {"case_name": "unloaded_month", "pickup_at": datetime(2026, 11, 1)},
                {"case_name": "missing_time", "pickup_at": None},
                {
                    "case_name": "negative_duration",
                    "dropoff_at": datetime(2026, 1, 10, 9),
                },
                {"case_name": "zero_distance", "trip_distance": 0.0},
                {"case_name": "nan_distance", "trip_distance": float("nan")},
                {"case_name": "infinite_distance", "trip_distance": float("inf")},
                {"case_name": "speed", "trip_distance": 20.0},
                {"case_name": "refund", "fare_amount": -5.0},
                {"case_name": "missing_charge", "total_amount": None},
                {"case_name": "nan_charge", "total_amount": float("nan")},
            ]
        )
        reasons = {row.case_name: row.quality_reason for row in self.flagged(frame).collect()}
        self.assertEqual(
            reasons,
            {
                "valid": "accepted",
                "old_year": "outside_target_year",
                "unloaded_month": "outside_loaded_months",
                "missing_time": "missing_timestamp",
                "negative_duration": "invalid_duration",
                "zero_distance": "invalid_distance",
                "nan_distance": "invalid_distance",
                "infinite_distance": "invalid_distance",
                "speed": "implausible_speed",
                "refund": "invalid_charge",
                "missing_charge": "invalid_charge",
                "nan_charge": "invalid_charge",
            },
        )

    def test_unknown_passengers_and_zones_are_not_invented_or_dropped(self):
        frame = self.trips(
            [
                {"case_name": "zero", "passenger_count": 0.0},
                {"case_name": "fraction", "passenger_count": 1.5},
                {
                    "case_name": "unknown_zone",
                    "pickup_location_id": 999,
                    "passenger_count": None,
                },
            ]
        )
        rows = {row.case_name: row for row in clean_trips(self.flagged(frame), self.zones).collect()}
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(row.passenger_count is None for row in rows.values()))
        self.assertEqual(rows["fraction"].passenger_count_reported, 1.5)
        self.assertEqual(rows["unknown_zone"].pickup_zone, "Unknown")

    def test_parquet_round_trip_preserves_rows_and_month(self):
        cleaned = clean_trips(self.flagged(self.trips([{}])), self.zones)
        with tempfile.TemporaryDirectory(prefix="taxi-test-") as directory:
            path = Path(directory) / "trips"
            cleaned.write.partitionBy("trip_month").parquet(str(path))
            restored = self.spark.read.parquet(str(path))
            self.assertEqual(restored.count(), 1)
            self.assertEqual(restored.first().trip_month, "2026-01")

    def test_zero_filled_hour_grid_does_not_drop_quiet_hours(self):
        pickups = self.spark.createDataFrame(
            [(1, datetime(2026, 1, 1, 0, 1)), (1, datetime(2026, 1, 1, 0, 20))],
            "pickup_location_id INT, pickup_at TIMESTAMP_NTZ",
        )
        selected = self.spark.createDataFrame([(1,)], "pickup_location_id INT")
        rows = (
            build_hourly_counts(pickups, selected, datetime(2026, 1, 1), datetime(2026, 1, 1, 3))
            .orderBy("hour_at")
            .collect()
        )
        self.assertEqual([row.pickups for row in rows], [2, 0, 0])

    def test_integer_baseline_metrics(self):
        frame = self.spark.createDataFrame([(10, 12), (20, 16), (0, 0)], "pickups LONG, lag_1 LONG")
        metrics = evaluate_forecast(frame, "lag_1")
        self.assertAlmostEqual(metrics["mae"], 2.0)
        self.assertAlmostEqual(metrics["wape_percent"], 20.0)
        self.assertAlmostEqual(metrics["bias"], -2 / 3)

    def test_monthly_schema_changes(self):
        frame = self.trips([{}]).select(
            F.col("pickup_at").alias("tpep_pickup_datetime"),
            F.col("dropoff_at").alias("tpep_dropoff_datetime"),
            F.col("pickup_location_id").alias("PULocationID"),
            F.col("dropoff_location_id").alias("DOLocationID"),
            "passenger_count",
            "trip_distance",
            "fare_amount",
            "total_amount",
        )
        with tempfile.TemporaryDirectory(prefix="taxi-schema-") as directory:
            older, newer = Path(directory) / "older", Path(directory) / "newer"
            frame.withColumn("passenger_count", F.col("passenger_count").cast("long")).write.parquet(str(older))
            frame.withColumn("request_source", F.lit("APP")).write.parquet(str(newer))
            combined = read_trips(self.spark, [older, newer])
            self.assertEqual(combined.count(), 2)
            self.assertEqual(combined.schema["passenger_count"].dataType.simpleString(), "double")
            self.assertEqual(combined.filter("request_source IS NULL").count(), 1)

    def test_features_exclude_current_and_future_target(self):
        hourly = self.spark.range(200).select(
            F.lit(1).alias("pickup_location_id"),
            F.expr("timestampadd(HOUR, id, TIMESTAMP_NTZ '2026-01-01 00:00:00')").alias("hour_at"),
            F.col("id").alias("pickups"),
        )
        cutoff = datetime(2026, 1, 8, 12)
        cutoff_literal = F.lit(str(cutoff)).cast("timestamp_ntz")
        original = add_forecast_features(hourly)
        changed = add_forecast_features(
            hourly.withColumn(
                "pickups",
                F.when(F.col("hour_at") >= cutoff_literal, 9999).otherwise(F.col("pickups")),
            )
        )
        columns = ["hour_at", "lag_1", "lag_24", "lag_168", "mean_previous_24"]
        before = original.filter(F.col("hour_at") <= cutoff_literal).select(*columns)
        after = changed.filter(F.col("hour_at") <= cutoff_literal).select(*columns)
        self.assertEqual(before.exceptAll(after).count(), 0)
        row = original.filter(F.col("hour_at") == cutoff_literal).first()
        self.assertEqual((row.lag_1, row.lag_24, row.lag_168), (179, 156, 12))
        self.assertAlmostEqual(row.mean_previous_24, 167.5)
        self.assertNotIn("pickups", FEATURE_COLUMNS)
        self.assertNotIn("duration_minutes", FEATURE_COLUMNS)


if __name__ == "__main__":
    unittest.main()
