import calendar
import csv
import sys
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
out = here / sys.argv[1]
with (here.parent / "run1" / "named.csv").open() as f:
    zones = {int(r["id"]): r for r in csv.DictReader(f)}
days = Counter(calendar.weekday(2026, 10, i) for i in range(1, 32))
keys = set()
errors, actual, rows = Counter(), Counter(), Counter()
with (out / "october_groups.csv").open() as f:
    it = csv.reader(f)
    next(it)
    for row in it:
        z, d, h, *y = map(int, row)
        assert (
            (z, d, h) not in keys and z in zones and 0 <= h < 24 and len(y) == days[d]
        )
        keys.add((z, d, h))
        rows[z] += len(y)
        actual[z] += sum(y)
        errors[z] += min(sum(abs(v - x) for v in y) for x in y)
        if (z, d, h) == (132, 3, 18):
            print("JFK Thursday at 18:00, sorted:", y)
assert len(keys) == 44184
for z in zones:
    assert rows[z] == 744 and actual[z] == int(zones[z]["test_pickups"])
order = sorted(zones, key=lambda z: (-int(zones[z]["train_pickups"]), z))
for n in [5, 50, 263]:
    a = sum(actual[z] for z in order[:n])
    err = sum(errors[z] for z in order[:n])
    print(n, err, a, "minimum WAPE %", 100 * err / a)
    if n == 263:
        assert err > 0.1 * a
