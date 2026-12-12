"""Fit a compact gradient-boosted tree model on the training period only."""

from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.regression import GBTRegressor

from nyc_taxi_flow.ml.features import FEATURE_COLUMNS


def fit_demand_model(training, max_depth, iterations, seed):
    indexer = StringIndexer(inputCol="zone_id", outputCol="zone_index", handleInvalid="keep")
    assembler = VectorAssembler(inputCols=FEATURE_COLUMNS, outputCol="features")
    regressor = GBTRegressor(
        labelCol="pickups", featuresCol="features", maxDepth=max_depth,
        maxIter=iterations, stepSize=0.1, maxBins=32, seed=seed,
        subsamplingRate=0.8,
    )
    return Pipeline(stages=[indexer, assembler, regressor]).fit(training)
