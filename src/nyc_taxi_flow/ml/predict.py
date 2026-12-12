"""Apply a fitted model and constrain demand forecasts to nonnegative values."""

from pyspark.sql import functions as F


def predict_demand(model, frame):
    return model.transform(frame).withColumn("prediction", F.greatest(F.lit(0.0), F.col("prediction")))
