"""Write generated Parquet data without changing the original inputs."""


def write_parquet(frame, path, partitions=None):
    writer = frame.write.mode("overwrite").option("compression", "snappy")
    if partitions:
        writer = writer.partitionBy(*partitions)
    writer.parquet(str(path))
