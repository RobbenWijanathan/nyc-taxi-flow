import csv
import math
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder.master("local[2]")
    .appName("Compare saved forecasts")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")
root = Path("/previous")
with (root / "capacity-plus/sweep.csv").open() as f:
    table = {
        (r["test"], int(r["depth"]), int(r["trees"])): r for r in csv.DictReader(f)
    }


def read(row):
    return spark.read.parquet(str(root / (row["source"] + "-predictions"))).where(
        F.col("zone_id").isin([132, 237, 161, 236, 186])
    )


rows = []
for depth in [3, 6, 9, 11]:
    for trees in [15, 50, 100]:
        a, b = [table[s, depth, trees] for s in ("five", "original_five")]
        keys = ["zone_id", "hour_at", "pickups"]
        both = (
            read(a)
            .select(*keys, F.abs(F.col("prediction") - F.col("pickups")).alias("five"))
            .join(
                read(b).select(
                    *keys, F.abs(F.col("prediction") - F.col("pickups")).alias("wide")
                ),
                keys,
            )
        )
        daily = (
            both.groupBy(F.to_date("hour_at").alias("day"), "zone_id")
            .agg(
                F.countDistinct("hour_at").alias("n"),
                F.avg("five").alias("five"),
                F.avg("wide").alias("wide"),
            )
            .collect()
        )
        assert len(daily) == 155 and all(r.n == 24 for r in daily)
        for field, expected in [("five", a), ("wide", b)]:
            assert math.isclose(
                sum(r[field] for r in daily) / 155, float(expected["mae"]), rel_tol=1e-8
            )
        rows.extend((depth, trees, r.day, r.zone_id, r.five, r.wide) for r in daily)
        print(depth, trees, "checked", flush=True)
with Path("/output/paired-zone-days.csv").open("x", newline="") as f:
    w = csv.writer(f)
    w.writerow(["depth", "trees", "day", "zone", "five", "wide"])
    w.writerows(sorted(rows))
spark.stop()
