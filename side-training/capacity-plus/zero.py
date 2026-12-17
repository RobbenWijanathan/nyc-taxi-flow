import csv
import math
from collections import defaultdict
from pathlib import Path

p = Path(__file__).resolve().parent
counts = defaultdict(list)
with (p / "trial" / "october_groups.csv").open() as f:
    r = csv.reader(f)
    next(r)
    for row in r:
        counts[int(row[0])].extend(map(int, row[3:]))
with (p.parent / "run1" / "named.csv").open() as f:
    ref = {int(z["id"]): z for z in csv.DictReader(f)}
ids = sorted(ref, key=lambda z: (-int(ref[z]["train_pickups"]), z))
assert len(ids) == 263
for z in ids:
    assert len(counts[z]) == 744 and sum(counts[z]) == int(ref[z]["test_pickups"])
with (p / "zero-check.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "locations",
            "hours",
            "zero_hours",
            "exact_match_pct",
            "pickups",
            "zero_mae",
            "zero_rmse",
            "zero_wape_pct",
            "historical_mae",
            "zero_beats_mean_zones",
        ]
    )
    for name, zones in [
        ("busiest five", ids[:5]),
        ("all named", ids),
        ("remaining 258", ids[5:]),
        ("ranks 151-263", ids[150:]),
    ]:
        y = [v for z in zones for v in counts[z]]
        n = len(y)
        score = [
            name,
            n,
            y.count(0),
            100 * y.count(0) / n,
            sum(y),
            sum(y) / n,
            math.sqrt(sum(v * v for v in y) / n),
            100.0,
            sum(float(ref[z]["baseline_mae"]) for z in zones) / len(zones),
            sum(sum(counts[z]) / 744 < float(ref[z]["baseline_mae"]) for z in zones),
        ]
        print(score)
        w.writerow(score)
for label, subset in [("five", ids[:5]), ("all", ids)]:
    total = sum(sum(counts[z]) for z in subset)
    absolute = sum(
        sum(abs(v - int(ref[z]["train_pickups"]) / 1464) for v in counts[z])
        for z in subset
    )
    print(
        label,
        "mean per zone, ignoring calendar:",
        absolute / (744 * len(subset)),
        100 * absolute / total,
    )
