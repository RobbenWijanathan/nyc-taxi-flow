import csv
import json
import math
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
original = here.parent / "run1"
run = here / sys.argv[1]


def load(p):
    return json.loads((p / "scores.json").read_text())


def rows(p, key):
    with (p / (key + ".csv")).open(encoding="utf8") as f:
        return {int(row["id"]): row for row in csv.DictReader(f)}


ref = load(original)
new = load(run)
for name in ("spark", "top", "raw", "valid"):
    assert ref[name] == new[name]
top = set(ref["top"])
expected = {"t100-d9", "t50-d11"}
if "partial" not in sys.argv:
    assert set(new["runs"]) == expected


def check(x, y):
    assert math.isclose(x, y, rel_tol=1e-8, abs_tol=1e-8), (x, y)


def evaluate(p, key, spec):
    data = rows(p, key)
    base = rows(here.parent / "capacity" / "trial", "t50-d9")
    assert set(data) == set(base) == set(range(1, 264))
    assert spec["bins"] == 266 and spec["training_rows"] == 385032
    assert (p / key / "metadata" / "_SUCCESS").exists()
    assert (p / (key + "-predictions") / "_SUCCESS").exists()
    if key != "named":
        assert key == f"t{spec['trees']}-d{spec['depth']}"
    for z, r in data.items():
        for col in ("train_pickups", "test_pickups", "baseline_mae", "baseline_rmse"):
            check(float(r[col]), float(base[z][col]))
    wins = sum(float(r["gbt_mae"]) < float(r["baseline_mae"]) for r in data.values())
    better = sum(
        float(r["gbt_mae"]) < float(base[z]["gbt_mae"]) for z, r in data.items()
    )
    for group, ids in [
        ("full", set(data)),
        ("original_five", top),
        ("others", set(data) - top),
    ]:
        metrics = spec["metrics"][group]
        volume = sum(int(data[z]["test_pickups"]) for z in ids)
        assert metrics["rows"] == 744 * len(ids) and metrics["pickups"] == volume
        for model, field in [("baseline", "baseline"), ("gbt", "prediction")]:
            mae = sum(float(data[z][model + "_mae"]) for z in ids) / len(ids)
            rmse = math.sqrt(
                sum(float(data[z][model + "_rmse"]) ** 2 for z in ids) / len(ids)
            )
            for value, target in zip(
                [mae, rmse, 100 * mae * 744 * len(ids) / volume], metrics[field]
            ):
                check(value, target)
    m = spec["metrics"]
    print(
        key,
        *(round(x, 5) for x in m["full"]["prediction"]),
        "top5",
        round(m["original_five"]["prediction"][0], 4),
        "others",
        round(m["others"]["prediction"][0], 4),
        "beat baseline/control",
        wins,
        better,
    )
    order = sorted(data, key=lambda z: (-int(data[z]["train_pickups"]), z))
    for start, end in [(0, 5), (5, 50), (50, 150), (150, 263)]:
        part = order[start:end]
        avg = lambda col: sum(float(data[z][col]) for z in part) / len(part)
        print(
            start + 1,
            end,
            round(avg("baseline_mae"), 4),
            round(avg("gbt_mae"), 4),
            sum(
                float(data[z]["gbt_mae"]) < float(data[z]["baseline_mae"]) for z in part
            ),
        )


previous = here.parent / "capacity" / "trial"
evaluate(previous, "t50-d9", load(previous)["runs"]["t50-d9"])
for key, spec in new["runs"].items():
    evaluate(run, key, spec)
