"""Create a small local Spark session suitable for the full notebook."""

import os
import sys

from pyspark.sql import SparkSession


def create_spark(settings):
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    spark = (
        SparkSession.builder.appName(settings["app_name"])
        .master(settings.get("master", "local[2]"))
        .config("spark.driver.memory", settings.get("driver_memory", "2g"))
        .config("spark.sql.shuffle.partitions", settings.get("shuffle_partitions", 8))
        .config("spark.sql.session.timeZone", "America/New_York")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.ui.showConsoleProgress", "false")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark
