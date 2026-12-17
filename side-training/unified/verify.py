import csv
import datetime
import gzip
import math
from pathlib import Path


def read(p):
    with open(p, encoding="utf8") as f:
        return list(csv.DictReader(f))


rows = read("metrics.csv")
assert len(rows) == (3 + 6 * 4 * 2) * 6


def eq(a, b):
    assert math.isclose(float(a), float(b), abs_tol=1e-9), (a, b)


for row in rows:
    if row["group"] != "all":
        continue
    parts = [
        r
        for r in rows
        if r["group"] != "all"
        and all(row[t] == r[t] for t in ["method", "depth", "trees_per_model"])
    ]
    assert len(parts) == 5
    for field, weight in [
        ("mae", "rows"),
        ("train_mae", "rows"),
        ("rmse", "rows"),
        ("bias_pct", "actual"),
        ("wape", "actual"),
    ]:
        power = 2 if field == "rmse" else 1
        eq(
            float(row[field]) ** power,
            sum(float(p[field]) ** power * int(p[weight]) for p in parts)
            / int(row[weight]),
        )
zones = read("one/zones.csv")
actual = {}
for f in Path("one/actual").glob("*.csv"):
    for z, h, y in csv.reader(f.open()):
        if int(h) >= 1464:
            key = int(z), int(h) - 1464
            assert key not in actual
            actual[key] = int(y)
assert len(actual) == 195672
lookup = read("comparison.csv")
assert len(lookup) == 144
slot = [
    (datetime.date(2026, 10, 1 + h // 24).weekday() * 24 + h % 24) for h in range(744)
]
for d in [3, 6, 9, 11]:
    csvs = {}
    for k in "GABCDE":
        with gzip.open(
            Path("one" if k in "GAC" else "two") / f"{k}{d}.csv.gz", "rt"
        ) as f:
            csvs[k] = {(int(r["zone"]), int(r["slot"])): r for r in csv.DictReader(f)}
    for r in lookup:
        if int(r["depth"]) != d or r["group"] != "all":
            continue
        global_err = spec_err = 0
        for row in zones:
            z = int(row["zone"])
            spec = csvs[row["group"]]
            for h, s in enumerate(slot):
                y = actual[z, h]
                global_err += abs(y - float(csvs["G"][z, s][r["global_trees"]]))
                spec_err += abs(y - float(spec[z, s][r["each_specialist"]]))
        eq(global_err / 195672, r["global_mae"])
        eq(spec_err / 195672, r["special_mae"])
        eq((spec_err - global_err) / 195672, r["delta"])
print("Verified 24 paired all-zone comparisons and all pooled metrics.")
