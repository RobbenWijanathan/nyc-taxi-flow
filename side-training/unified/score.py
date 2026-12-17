import csv
import json
from datetime import date
from pathlib import Path

import numpy as np


def read(path):
    return list(csv.DictReader(open(path)))


def save(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


zones = read("one/zones.csv")
groups = {
    k: np.array([int(r["zone"]) - 1 for r in zones if r["group"] == k]) for k in "ABCDE"
}
assert list(map(len, groups.values())) == [5, 20, 50, 75, 113]
assert sorted(np.concatenate(list(groups.values()))) == list(range(263))
groups["all"] = np.arange(263)
y = np.full((263, 2208), -1)
for f in Path("one/actual").glob("*.csv"):
    z, t, v = np.loadtxt(f, delimiter=",", dtype=int).T
    y[z - 1, t] = v
assert y.min() == 0 and y[:, :1464].sum() == 7200261 and y[:, 1464:].sum() == 4359669
for row in zones:
    a = y[int(row["zone"]) - 1]
    assert (a[:1464].sum(), a[1464:].sum()) == (int(row["train"]), int(row["oct"]))
slot = (np.arange(2208) + 24 * date(2026, 8, 1).weekday()) % 168


def mean(key):
    return np.stack(
        [y[:, :1464][:, key[:1464] == i].mean(1) for i in range(key.max() + 1)], 1
    )[:, key]


rows = []
comp = []
cost = []
daily = []


def score(label, p, d=0, n=0):
    for k, idx in groups.items():
        tr = p[idx, :1464] - y[idx, :1464]
        a = y[idx, 1464:]
        e = p[idx, 1464:] - a
        rows.append(
            dict(
                method=label,
                depth=d,
                trees_per_model=n,
                group=k,
                rows=a.size,
                actual=a.sum(),
                train_mae=abs(tr).mean(),
                mae=abs(e).mean(),
                rmse=np.sqrt((e**2).mean()),
                wape=100 * abs(e).sum() / a.sum(),
                bias_pct=100 * e.sum() / a.sum(),
                active_mae=abs(e[a > 0]).mean(),
                empty_mae=abs(e[a == 0]).mean(),
            )
        )


score("zero", y * 0)
score("weekend", mean(slot % 24 + 24 * (slot >= 120)))
score("weekday", mean(slot))
prior = read("/prior/capacity-plus/sweep.csv")
for d in [3, 6, 9, 11]:
    p = {}
    meta = {}
    for k in "GABCDE":
        f = Path("one" if k in "GAC" else "two") / f"{k}{d}"
        meta[k] = json.loads(f.with_suffix(".json").read_text())
        idx = groups["all" if k == "G" else k]
        a = np.loadtxt(f.with_suffix(".csv.gz"), delimiter=",", skiprows=1)
        assert a.shape == (len(idx) * 168, 8)
        z, s = a[:, :2].astype(int).T
        assert set(z - 1) == set(idx) and s.min() == 0 and s.max() == 167
        for n, v in zip([3, 10, 15, 20, 50, 100], a[:, 2:].T):
            arr = p.setdefault(
                ("global" if k == "G" else "special", n), np.full((263, 168), np.nan)
            )
            arr[z - 1, s] = v
            cost.append(
                dict(
                    group=k,
                    depth=d,
                    trees=n,
                    nodes=meta[k]["nodes"][str(n)],
                    fit_seconds_100_only=meta[k]["seconds"] if n == 100 else "",
                )
            )
    for key, a in p.items():
        assert np.isfinite(a).all()
        p[key] = a[:, slot]
        score(key[0], p[key], d, key[1])
    for n in (15, 50, 100):
        for mode, m in [("per_model", n), ("total", n // 5)]:
            g = p["global", n][:, 1464:]
            b = p["special", m][:, 1464:]
            for k, idx in groups.items():
                a = y[idx, 1464:]
                eg = abs(g[idx] - a)
                es = abs(b[idx] - a)
                delta = (es - eg).reshape(len(idx), 31, 24).mean((0, 2))
                comp.append(
                    dict(
                        mode=mode,
                        depth=d,
                        global_trees=n,
                        each_specialist=m,
                        group=k,
                        global_mae=eg.mean(),
                        special_mae=es.mean(),
                        delta=delta.mean(),
                        reduction_pct=-100 * delta.mean() / eg.mean(),
                        special_days=int((delta < 0).sum()),
                        special_zones=int((es.mean(1) < eg.mean(1)).sum()),
                        global_nodes=meta["G"]["nodes"][str(n)],
                        specialist_nodes=sum(meta[l]["nodes"][str(m)] for l in "ABCDE"),
                    )
                )
                for i, v in enumerate(delta):
                    daily.append(
                        dict(
                            mode=mode,
                            depth=d,
                            global_trees=n,
                            group=k,
                            oct_day=i + 1,
                            delta=v,
                        )
                    )
checks = []
for r in prior:
    if r["test"] == "others":
        continue
    key = {
        "named": ("global", "all"),
        "five": ("special", "A"),
        "original_five": ("global", "A"),
    }[r["test"]]
    (s,) = [
        v
        for v in rows
        if (v["method"], v["group"]) == key
        and v["depth"] == int(r["depth"])
        and v["trees_per_model"] == int(r["trees"])
    ]
    checks.append(
        dict(
            scope=r["test"],
            depth=r["depth"],
            trees=r["trees"],
            previous=r["mae"],
            current=s["mae"],
            delta=s["mae"] - float(r["mae"]),
        )
    )
assert len(checks) == 36
for path, r in [
    ("metrics", rows),
    ("comparison", comp),
    ("cost", cost),
    ("daily", daily),
    ("checks", checks),
]:
    save(path + ".csv", r)
print("Largest prior MAE discrepancy", max(abs(r["delta"]) for r in checks))
