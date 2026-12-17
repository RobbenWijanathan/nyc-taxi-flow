import csv
import json
import math
import sys
from pathlib import Path

from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.regression import GBTRegressor
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

data, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
spark = (
    SparkSession.builder.master("local[2]")
    .appName("Taxi side training")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.files.maxPartitionBytes", 32 * 1024 * 1024)
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")
files = [
    str(data / "yellow_tripdata_2026" / f"yellow_tripdata_2026-{m:02}.parquet")
    for m in (8, 9, 10)
]
raw = spark.read.parquet(*files).selectExpr(
    "cast(PULocationID as int) zone_id",
    "cast(tpep_pickup_datetime as timestamp_ntz) pickup_at",
)
pickup = raw.where(
    "pickup_at >= timestamp_ntz '2026-08-01' and pickup_at < timestamp_ntz '2026-11-01'"
)
counts = (
    pickup.groupBy(
        "zone_id",
        F.date_trunc("hour", "pickup_at").cast("timestamp_ntz").alias("hour_at"),
    )
    .count()
    .cache()
)
assert counts.select(F.to_date("hour_at")).distinct().count() == 92
totals = (
    counts.groupBy("zone_id")
    .agg(
        F.sum("count").alias("total"),
        F.sum(F.when(F.month("hour_at") < 10, F.col("count")).otherwise(0)).alias(
            "train"
        ),
    )
    .collect()
)
vol = {r.zone_id: (r.train, r.total - r.train) for r in totals}
print(
    "data",
    sum(map(sum, vol.values())),
    {k: v for k, v in vol.items() if k is None or not 1 <= k <= 263},
    flush=True,
)
assert sum(map(sum, vol.values())) == 11578807
assert set(vol) <= set(range(1, 266))
with (data / "taxi_zone_lookup.csv").open(encoding="utf-8-sig") as fh:
    names = {int(row["LocationID"]): row["Zone"] for row in csv.DictReader(fh)}
assert set(names) == set(range(1, 266))
top = sorted(range(1, 264), key=lambda z: (-vol.get(z, (0, 0))[0], z))[:5]
assert set(top) == {132, 161, 186, 236, 237}
clock = spark.range(92 * 24).selectExpr(
    "timestampadd(HOUR,id,TIMESTAMP_NTZ '2026-08-01') hour_at"
)
zones = spark.range(1, 266).selectExpr("cast(id as int) zone_id")
grid = (
    clock.crossJoin(zones)
    .join(counts, ["zone_id", "hour_at"], "left")
    .fillna({"count": 0})
    .withColumnRenamed("count", "pickups")
)
hour, day = F.hour("hour_at"), F.weekday("hour_at")
features = grid.withColumns(
    {
        "zone_label": F.col("zone_id").cast("string"),
        "hour": hour,
        "weekend": (day >= 5).cast("int"),
        "hour_sin": F.sin(hour * 2 * math.pi / 24),
        "hour_cos": F.cos(hour * 2 * math.pi / 24),
        "day_sin": F.sin(day * 2 * math.pi / 7),
        "day_cos": F.cos(day * 2 * math.pi / 7),
    }
).cache()
assert features.count() == 265 * 2208
train = features.where(F.month("hour_at") < 10)
test = features.where(F.month("hour_at") == 10)
baseline = train.groupBy("zone_id", "hour", "weekend").agg(
    F.avg("pickups").alias("baseline")
)
input_cols = ["zone_index", "hour_sin", "hour_cos", "day_sin", "day_cos", "weekend"]

import gzip
import time

rank = sorted(range(1, 264), key=lambda z: (-vol.get(z, (0, 0))[0], z))
sets = dict(zip("ABCDE", [rank[:5], rank[5:25], rank[25:75], rank[75:150], rank[150:]]))
sets["G"] = rank
worker = out.name
if worker == "one":
    with (out / "zones.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["zone", "name", "rank", "group", "train", "oct"])
        for k in "ABCDE":
            for z in sets[k]:
                w.writerow([z, names[z], rank.index(z) + 1, k, *vol.get(z, (0, 0))])
    grid.where("zone_id<=263").selectExpr(
        "zone_id", "timestampdiff(HOUR,timestamp_ntz '2026-08-01',hour_at) t", "pickups"
    ).write.mode("overwrite").csv(str(out / "actual"))
j = spark._jvm


def cut(a, n, weights=False):
    b = spark.sparkContext._gateway.new_array(
        j.double
        if weights
        else j.org.apache.spark.ml.regression.DecisionTreeRegressionModel,
        n,
    )
    j.java.lang.System.arraycopy(a, 0, b, 0, n)
    return b


from pyspark.sql import DataFrame

for k in "GAC" if worker == "one" else "EDB":
    rows = train.where(F.col("zone_id").isin(sets[k]))
    pipe = Pipeline(
        stages=[
            StringIndexer(
                inputCol="zone_label", outputCol="zone_index", handleInvalid="keep"
            ),
            VectorAssembler(inputCols=input_cols, outputCol="features"),
        ]
    )
    start = time.perf_counter()
    x = (
        pipe.fit(rows)
        .transform(rows)
        .selectExpr("zone_id", "weekday(hour_at)*24+hour slot", "features", "pickups")
        .cache()
    )
    assert x.count() == 1464 * len(sets[k])
    keys = x.dropDuplicates(["zone_id", "slot"]).cache()
    assert keys.count() == 168 * len(sets[k])
    prep = time.perf_counter() - start
    for d in (3, 6, 9, 11):
        dest = out / f"{k}{d}.csv.gz"
        if dest.exists():
            continue
        print("START", k, d, flush=True)
        start = time.perf_counter()
        model = GBTRegressor(
            labelCol="pickups", maxIter=100, maxDepth=d, maxBins=266, seed=42
        ).fit(x)
        elapsed = time.perf_counter() - start
        m = model._java_obj
        assert m.getNumTrees() == 100
        scores = keys
        nodes = {}
        for n in (3, 10, 15, 20, 50, 100):
            sub = j.org.apache.spark.ml.regression.GBTRegressionModel(
                "prefix" + str(n), cut(m.trees(), n), cut(m.treeWeights(), n, True), 6
            )
            nodes[n] = sub.totalNumNodes()
            scores = DataFrame(
                sub.setPredictionCol("p" + str(n)).transform(scores._jdf), spark
            )
        table = scores.drop("features", "pickups").collect()
        with gzip.open(out / "writing.gz", "wt") as f:
            w = csv.writer(f)
            w.writerow(["zone", "slot", *nodes])
            for r in table:
                w.writerow([*r[:2], *[max(0, v) for v in r[2:]]])
        (out / f"{k}{d}.json").write_text(
            json.dumps(dict(seconds=elapsed, nodes=nodes, prep=prep))
        )
        (out / "writing.gz").replace(dest)
        print("DONE", k, d, elapsed, flush=True)
    keys.unpersist()
    x.unpersist()
spark.stop()
