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
out.mkdir(parents=True, exist_ok=False)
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
results = {
    "spark": spark.version,
    "top": top,
    "raw": raw.count(),
    "valid": sum(map(sum, vol.values())),
    "runs": {},
}
ids = top
bins = 266
for trees, depth in [(100, 9)]:
    label = f"t{trees}-d{depth}"
    print("Fitting", label, flush=True)
    where = F.col("zone_id").isin(ids)
    model = Pipeline(
        stages=[
            StringIndexer(
                inputCol="zone_label", outputCol="zone_index", handleInvalid="keep"
            ),
            VectorAssembler(inputCols=input_cols, outputCol="features"),
            GBTRegressor(
                labelCol="pickups", maxIter=trees, maxDepth=depth, maxBins=bins, seed=42
            ),
        ]
    ).fit(train.where(where))
    assert model.stages[-1].getNumTrees == trees
    print("Nodes", model.stages[-1]._java_obj.totalNumNodes(), flush=True)
    model.write().save(str(out / label))
    pred = (
        model.transform(test.where(where))
        .join(baseline, ["zone_id", "hour", "weekend"])
        .withColumn("prediction", F.greatest(F.lit(0.0), F.col("prediction")))
        .select("zone_id", "hour_at", "pickups", "baseline", "prediction")
        .cache()
    )
    assert pred.count() == len(ids) * 744
    pred.write.parquet(str(out / (label + "-predictions")))
    aggs = [F.sum("pickups").alias("actual"), F.count("*").alias("rows")]
    for col in ["baseline", "prediction"]:
        e = F.col(col) - F.col("pickups")
        aggs.extend(
            [F.sum(F.abs(e)).alias(col + "_abs"), F.sum(e * e).alias(col + "_sq")]
        )
    byzone = {
        row.zone_id: row.asDict()
        for row in pred.groupBy("zone_id").agg(*aggs).collect()
    }

    def scores(keys):
        def total(field):
            return sum(byzone[z][field] for z in keys)

        n = total("rows")
        y = total("actual")
        ans = {"rows": n, "pickups": y}
        for m in ("baseline", "prediction"):
            a = total(m + "_abs")
            ans[m] = [
                a / n,
                math.sqrt(total(m + "_sq") / n),
                100 * a / y if y else None,
            ]
        return ans

    groups = {"full": ids, "original_five": top}

    report = {g: scores(k) for g, k in groups.items()}
    print(label, report, flush=True)
    with (out / (label + ".csv")).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "id",
                "zone",
                "train_pickups",
                "test_pickups",
                "baseline_mae",
                "baseline_rmse",
                "baseline_wape",
                "gbt_mae",
                "gbt_rmse",
                "gbt_wape",
            ]
        )
        for z in ids:
            a = scores([z])
            assert a["rows"] == 744 and a["pickups"] == vol.get(z, (0, 0))[1]
            writer.writerow(
                [
                    z,
                    names[z],
                    vol.get(z, (0, 0))[0],
                    a["pickups"],
                    *a["baseline"],
                    *a["prediction"],
                ]
            )
    results["runs"][label] = {
        "nodes": model.stages[-1]._java_obj.totalNumNodes(),
        "trees": trees,
        "depth": depth,
        "bins": bins,
        "training_rows": len(ids) * 1464,
        "metrics": report,
    }
    (out / "scores.json").write_text(json.dumps(results, indent=2))
    pred.unpersist()


def read(folder):
    return (
        spark.read.parquet(folder)
        .where(F.col("zone_id").isin(top))
        .select("zone_id", "hour_at", "pickups", "prediction")
    )


old = read("/side/busy/t100-d9-predictions").withColumnRenamed("prediction", "old")
wide = read("/side/trial/t100-d9-predictions").withColumnRenamed("prediction", "wide")
paired = old.join(wide, ["zone_id", "hour_at", "pickups"]).join(
    pred.select("zone_id", "hour_at", "pickups", "prediction"),
    ["zone_id", "hour_at", "pickups"],
)
days = (
    paired.groupBy(F.to_date("hour_at").alias("date"))
    .agg(
        F.count("*").alias("n"),
        F.avg(F.abs(F.col("old") - F.col("pickups"))).alias("five"),
        F.avg(F.abs(F.col("wide") - F.col("pickups"))).alias("wide"),
        F.max(F.abs(F.col("old") - F.col("prediction"))).alias("max_bin_change"),
    )
    .orderBy("date")
    .collect()
)
assert len(days) == 31 and all(row.n == 120 for row in days)
with (out / "paired.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(days[0].asDict().keys())
    w.writerows(days)
print(
    "days worse",
    sum(row.wide > row.five for row in days),
    "max bin change",
    max(row.max_bin_change for row in days),
)
spark.stop()
