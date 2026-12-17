import csv
import json
import math
from pathlib import Path

p = Path(__file__).resolve().parent


def load(folder):
    return json.loads((folder / "scores.json").read_text())["runs"]


prior = p.parent / "run1"
current = p / "scope"
for label, n in [("five", 5), ("all", 265)]:
    r = load(current)[label]
    old = load(prior)[label]
    assert (r["trees"], r["depth"], r["bins"], r["training_rows"]) == (
        50,
        6,
        old["bins"],
        1464 * n,
    )
    assert (current / label / "metadata" / "_SUCCESS").exists()
    assert (current / (label + "-predictions") / "_SUCCESS").exists()
    for key, m in r["metrics"].items():
        assert (
            m["rows"] == old["metrics"][key]["rows"]
            and m["pickups"] == old["metrics"][key]["pickups"]
        )
        for x, y in zip(m["baseline"], old["metrics"][key]["baseline"]):
            assert math.isclose(x, y)
    m = r["metrics"]["full"]
    with (current / (label + ".csv")).open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == n and sum(int(z["test_pickups"]) for z in rows) == m["pickups"]
    mae = sum(float(z["gbt_mae"]) for z in rows) / n
    rmse = math.sqrt(sum(float(z["gbt_rmse"]) ** 2 for z in rows) / n)
    for x, y in zip(m["prediction"], [mae, rmse, mae * n * 744 * 100 / m["pickups"]]):
        assert math.isclose(x, y)
    print(label, m)
