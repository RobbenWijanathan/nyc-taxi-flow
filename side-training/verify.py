import csv
import json
import math
import sys
from pathlib import Path

folder = Path(sys.argv[1])
scores = json.loads((folder / "scores.json").read_text())
assert scores["valid"] == 11578807 and scores["raw"] == 11578854
top = set(scores["top"])


def near(x, y):
    assert math.isclose(x, y, rel_tol=1e-8, abs_tol=1e-8), (x, y)


def pool(rows, method):
    mae = sum(float(z[method + "_mae"]) for z in rows) / len(rows)
    rmse = math.sqrt(sum(float(z[method + "_rmse"]) ** 2 for z in rows) / len(rows))
    return (
        mae,
        rmse,
        100 * mae * 744 * len(rows) / sum(int(z["test_pickups"]) for z in rows),
    )


data = {}
for label, n in [("five", 5), ("named", 263), ("all", 265)]:
    with (folder / (label + ".csv")).open() as f:
        rows = list(csv.DictReader(f))
    data[label] = {int(z["id"]): z for z in rows}
    assert len(rows) == len(data[label]) == n
    assert set(data[label]) == (top if n == 5 else set(range(1, n + 1)))
    assert (folder / label / "metadata" / "_SUCCESS").exists()
    assert (folder / (label + "-predictions") / "_SUCCESS").exists()
    run = scores["runs"][label]
    assert run["training_rows"] == 1464 * n
    for group, res in run["metrics"].items():
        sub = [
            z
            for z in rows
            if {
                "full": True,
                "original_five": int(z["id"]) in top,
                "named": int(z["id"]) <= 263,
                "others": int(z["id"]) <= 263 and int(z["id"]) not in top,
            }[group]
        ]
        assert res["rows"] == 744 * len(sub)
        assert res["pickups"] == sum(int(z["test_pickups"]) for z in sub)
        for m, field in [("baseline", "baseline"), ("gbt", "prediction")]:
            for x, y in zip(pool(sub, m), res[field]):
                near(x, y)
        print(
            label,
            group,
            res["pickups"],
            *[tuple(round(x, 4) for x in res[f]) for f in ("baseline", "prediction")],
        )
    print(
        "train/test, zero train/test zones:",
        *[sum(int(z[f]) for z in rows) for f in ("train_pickups", "test_pickups")],
        *[sum(int(z[f]) == 0 for z in rows) for f in ("train_pickups", "test_pickups")],
    )
for label in ("five", "named"):
    for i, z in data[label].items():
        for field in ("train_pickups", "test_pickups", "baseline_mae", "baseline_rmse"):
            near(float(z[field]), float(data["all"][i][field]))
assert (
    sum(int(z["train_pickups"]) + int(z["test_pickups"]) for z in data["all"].values())
    == scores["valid"]
)
assert (
    set(
        sorted(
            data["named"], key=lambda i: (-int(data["named"][i]["train_pickups"]), i)
        )[:5]
    )
    == top
)
print("Reconciled all cohorts.")
