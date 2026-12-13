"""Hourly demand features, a Spark ML model, and forecast errors."""

import math
from pyspark.sql import Window, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.regression import GBTRegressor

FEATURE_COLUMNS = [
    "zone_index",
    "lag_1",
    "lag_24",
    "lag_168",
    "mean_previous_24",
    "hour_sin",
    "hour_cos",
    "weekday_sin",
    "weekday_cos",
    "is_weekend",
]


def build_hourly_counts(pickups, selected_zones, start, end):
    spark = pickups.sparkSession
    hours = int((end - start).total_seconds() // 3600)
    grid = (
        spark.range(hours)
        .select(F.expr(f"timestampadd(HOUR, id, TIMESTAMP_NTZ '{start:%Y-%m-%d %H:%M:%S}')").alias("hour_at"))
        .crossJoin(selected_zones.select("pickup_location_id"))
    )
    counts = (
        pickups.join(
            F.broadcast(selected_zones.select("pickup_location_id")),
            "pickup_location_id",
        )
        .withColumn("hour_at", F.date_trunc("hour", "pickup_at").cast("timestamp_ntz"))
        .groupBy("pickup_location_id", "hour_at")
        .count()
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
    return frame.withColumns(
        {
            "hour_sin": F.sin(hour * 2 * math.pi / 24),
            "hour_cos": F.cos(hour * 2 * math.pi / 24),
            "weekday_sin": F.sin(weekday * 2 * math.pi / 7),
            "weekday_cos": F.cos(weekday * 2 * math.pi / 7),
            "is_weekend": (weekday >= 5).cast("double"),
            "zone_id": F.col("pickup_location_id").cast("string"),
        }
    ).filter(F.col("lag_168").isNotNull())


def fit_demand_model(training, max_depth, seed=42):
    indexer = StringIndexer(inputCol="zone_id", outputCol="zone_index", handleInvalid="keep")
    assembler = VectorAssembler(inputCols=FEATURE_COLUMNS, outputCol="features")
    regressor = GBTRegressor(
        labelCol="pickups",
        featuresCol="features",
        maxDepth=max_depth,
        maxIter=30,
        stepSize=0.1,
        maxBins=32,
        seed=seed,
        subsamplingRate=0.8,
    )
    return Pipeline(stages=[indexer, assembler, regressor]).fit(training)


def predict_demand(model, frame):
    return model.transform(frame).withColumn("prediction", F.greatest(F.lit(0.0), F.col("prediction")))


def evaluate_forecast(frame, prediction_col="prediction"):
    error = F.col(prediction_col).cast("double") - F.col("pickups")
    result = frame.agg(
        F.avg(F.abs(error)).alias("mae"),
        F.sqrt(F.avg(error * error)).alias("rmse"),
        F.sum(F.abs(error)).alias("absolute_error"),
        F.sum("pickups").alias("actual"),
        F.avg(error).alias("bias"),
    ).first()
    return {
        "mae": result.mae,
        "rmse": result.rmse,
        "bias": result.bias,
        "wape_percent": 100 * result.absolute_error / result.actual if result.actual else None,
    }
