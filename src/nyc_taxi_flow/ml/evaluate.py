"""Evaluate count forecasts; WAPE remains defined when individual hours have zero trips."""

from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql import functions as F


def evaluate_forecast(predictions, prediction_col="prediction"):
    predictions = predictions.withColumn(prediction_col, F.col(prediction_col).cast("double"))
    evaluator = RegressionEvaluator(labelCol="pickups", predictionCol=prediction_col)
    totals = predictions.agg(
        F.sum(F.abs(F.col(prediction_col) - F.col("pickups"))).alias("absolute_error"),
        F.sum("pickups").alias("actual"),
        F.avg(F.col(prediction_col) - F.col("pickups")).alias("bias"),
    ).first()
    return {
        "mae": evaluator.setMetricName("mae").evaluate(predictions),
        "rmse": evaluator.setMetricName("rmse").evaluate(predictions),
        "wape_percent": 100 * totals.absolute_error / totals.actual if totals.actual else None,
        "bias": totals.bias,
    }
