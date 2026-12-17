import csv
import json
import math
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
old = here.parent / "run1"
prior = here.parent / "capacity"


def load(p):
    return json.loads((p / "scores.json").read_text())


def zones(p, label):
    with (p / (label + ".csv")).open(encoding="utf8") as f:
        return {int(r["id"]): r for r in csv.DictReader(f)}


original = load(old)
ref = zones(old, "named")
busy = set(original["top"])
all_ids = set(ref)
assert len(busy) == 5 and len(all_ids) == 263
configs = [
    (old, "named", "named", 15, 3),
    (old, "five", "five", 15, 3),
    (prior / "scope", "five", "five", 50, 6),
]
for p, scope in [
    (prior / "trial", "named"),
    (here / "trial", "named"),
    (here / "extra", "named"),
    (here / "busy", "five"),
]:
    if not (p / "scores.json").exists() and "--partial" in sys.argv:
        continue
    for key, r in load(p)["runs"].items():
        configs.append((p, key, scope, r["trees"], r["depth"]))
table = {}


def check(x, y):
    assert math.isclose(x, y, abs_tol=1e-8, rel_tol=1e-8), (x, y)


for p, key, scope, trees, depth in configs:
    src = load(p)
    assert all(src[k] == original[k] for k in ("spark", "top", "raw", "valid"))
    r = src["runs"][key]
    ids = busy if scope == "five" else all_ids
    data = zones(p, key)
    assert ids == set(data)
    assert r["training_rows"] == 1464 * len(ids) and r["bins"] == (
        32 if scope == "five" else 266
    )
    assert (p / key / "metadata" / "_SUCCESS").exists() and (
        p / (key + "-predictions") / "_SUCCESS"
    ).exists()
    for z, row in data.items():
        for f in ("train_pickups", "test_pickups", "baseline_mae", "baseline_rmse"):
            check(float(row[f]), float(ref[z][f]))
    for name, subset in [("full", ids)] + (
        [("original_five", busy), ("others", ids - busy)] if scope == "named" else []
    ):
        m = r["metrics"][name]
        n = len(subset)
        assert m["rows"] == 744 * n and m["pickups"] == sum(
            int(ref[z]["test_pickups"]) for z in subset
        )
        for model, field in [("baseline", "baseline"), ("gbt", "prediction")]:
            mae = sum(float(data[z][model + "_mae"]) for z in subset) / n
            rmse = math.sqrt(
                sum(float(data[z][model + "_rmse"]) ** 2 for z in subset) / n
            )
            for x, y in zip(
                m[field], [mae, rmse, 100 * mae * m["rows"] / m["pickups"]]
            ):
                check(x, y)
        wins = sum(
            float(data[z]["gbt_mae"]) < float(data[z]["baseline_mae"]) for z in subset
        )
        cohort = scope if name == "full" else name
        idx = cohort, depth, trees
        assert idx not in table
        table[idx] = dict(
            train=scope,
            test=cohort,
            depth=depth,
            trees=trees,
            rows=m["rows"],
            zones=n,
            mae=m["prediction"][0],
            rmse=m["prediction"][1],
            wape=m["prediction"][2],
            base_mae=m["baseline"][0],
            base_rmse=m["baseline"][1],
            base_wape=m["baseline"][2],
            wins=wins,
            source=(p / key).relative_to(here.parent).as_posix(),
        )
for scope in ("named", "five", "original_five"):
    print(scope, "WAPE by depth and count (15,50,100)")
    for d in (3, 6, 9, 11):
        print(
            d,
            *[
                round(table.get((scope, d, t), {}).get("wape", 0), 3) or "-"
                for t in (15, 50, 100)
            ],
        )
if "--partial" not in sys.argv:
    assert len(configs) == 24
    assert set(table) == {
        (s, d, t)
        for s in ["named", "five", "original_five", "others"]
        for d in [3, 6, 9, 11]
        for t in [15, 50, 100]
    }
    with (here / "sweep.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=next(iter(table.values())).keys())
        w.writeheader()
        w.writerows(table[k] for k in sorted(table))
    for s in ["named", "five", "original_five", "others"]:
        print(
            min((r for r in table.values() if r["test"] == s), key=lambda r: r["mae"])
        )
