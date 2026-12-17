import csv
import math
from pathlib import Path

import fitz

root = Path(__file__).resolve().parent
with (root / "sweep.csv").open() as f:
    data = {(r["test"], int(r["depth"]), int(r["trees"])): r for r in csv.DictReader(f)}
depths = (3, 6, 9, 11)
sizes = (15, 50, 100)
ink = (0.12, 0.12, 0.11)
muted = (0.34, 0.33, 0.30)
light = (0.82, 0.81, 0.77)
bg = (0.97, 0.96, 0.93)
colors = [(0.75, 0.27, 0.025), (0.045, 0.405, 0.436), (0.30, 0.24, 0.65)]
gold = (1, 0.71, 0.17)
pdf = fitz.open()


def put(x, y, t, sz=16, col=ink, font="helv", align=0):
    w = fitz.get_text_length(t, fontname=font, fontsize=sz)
    x -= w * align
    assert x >= 0 and x + w < 1200, (t, x, w)
    page.insert_text((x, y), t, fontsize=sz, fontname=font, color=col)


def line(x, y, x1, y1, c=light, width=1, dashed=False):
    page.draw_line(
        (x, y), (x1, y1), color=c, width=width, dashes="[5 4] 0" if dashed else None
    )


def start(title, subtitle):
    global page
    page = pdf.new_page(width=1200, height=675)
    page.draw_rect(page.rect, fill=bg, color=None)
    put(47, 40, "NYC TAXI FLOW     /     MODEL CAPACITY", 15, muted, "hebo")
    put(1150, 40, "OCTOBER 2026     /     " + str(len(pdf)), 15, muted, "hebo", 1)
    line(47, 54, 1150, 54, gold, 3)
    put(45, 104, title, 40, ink, "tibo")
    put(47, 139, subtitle, 19)


def finish(name):
    line(47, 610, 1150, 610)
    put(
        47,
        640,
        "Training: August and September 2026. October was reused to compare settings. Lower error is better.",
        16,
        muted,
    )
    page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(root / (name + ".png"))


def plot(k):
    x = lambda d: 96 + (d - 3) * 61
    y = lambda v: 509 - (v - 10) * 8
    put(48, 185, "Weighted absolute percentage error (WAPE)", 19, ink, "hebo")
    for j, t in enumerate(sizes):
        left = 64 + j * 165
        line(left, 214, left + 29, 214, colors[j], 3)
        put(left + 35, 219, f"{t} trees", 16, colors[j], "hebo")
    for v in (10, 20, 30, 40):
        line(93, y(v), 598, y(v))
        put(82, y(v) + 6, str(v) + "%", 15, muted, "helv", 1)
    base = float(data[k, 3, 15]["base_wape"])
    line(93, y(base), 598, y(base), ink, 1.8, True)
    for j, t in enumerate(sizes):
        pts = [(x(d), y(float(data[k, d, t]["wape"]))) for d in depths]
        page.draw_polyline(pts, color=colors[j], width=2.75)
        for u, v in pts:
            page.draw_circle((u, v), 4.2, color=colors[j], fill=bg, width=2)
    for d in depths:
        put(x(d), 533, str(d), 16, ink, "hebo", 0.5)
    put(341, 558, "Maximum tree depth", 16, muted, "helv", 0.5)
    line(54, 584, 93, 584, ink, 1.8, True)
    put(100, 590, f"Historical average: {base:.2f}%     /     Target: 10% WAPE", 16)


def table(k):
    x = [656, 782, 883, 996, 1134]
    for i, t in enumerate(("Depth", "Trees", "MAE", "RMSE", "WAPE")):
        put(x[i], 187, t, 16, muted, "hebo", int(i > 0))
    line(647, 198, 1149, 198, ink)
    best = min((float(data[k, d, t]["wape"]), d, t) for d in depths for t in sizes)
    for j, (d, t) in enumerate((d, t) for d in depths for t in sizes):
        r = data[k, d, t]
        y = 220 + j * 25
        win = (d, t) == best[1:]
        if win:
            page.draw_rect((648, y - 18, 1148, y + 6), color=None, fill=(1, 0.87, 0.58))
        for i, v in enumerate(
            [
                str(d) if j % 3 == 0 else "",
                str(t),
                *[f"{float(r[a]):.3f}" for a in ("mae", "rmse", "wape")],
            ]
        ):
            put(
                x[i],
                y,
                v + ("%" if i == 4 else ""),
                16,
                colors[j % 3] if i == 1 else ink,
                "hebo" if win else "helv",
                int(i > 0),
            )
        if j % 3 == 2:
            line(647, y + 7, 1149, y + 7)
    put(x[0], 524, "Baseline", 16, ink, "hebo")
    for i, a in enumerate(("base_mae", "base_rmse", "base_wape")):
        put(
            x[i + 2],
            524,
            f"{float(r[a]):.3f}" + ("%" if i == 2 else ""),
            16,
            ink,
            "hebo",
            1,
        )
    put(648, 559, "MAE and RMSE use pickups per zone-hour.", 16, muted)
    put(648, 588, "Gold marks the lowest WAPE among tree models.", 16, muted)


for k, title, subtitle in [
    (
        "named",
        "All 263 named zones",
        "Each model trains on 385,032 zone-hours. October includes 195,672 forecasts and 4,359,669 recorded pickups.",
    ),
    (
        "five",
        "The five busiest training zones",
        "Each model trains on 7,320 zone-hours. October includes 3,720 forecasts and 830,256 recorded pickups.",
    ),
    (
        "original_five",
        "All-zone models on the same five busy zones",
        "Training covers 263 named locations. Evaluation uses exactly the same 3,720 zone-hours as the five-zone experiment.",
    ),
]:
    start(title, subtitle)
    plot(k)
    table(k)
    finish(k)
start(
    "Does broader training help the five busy zones?",
    "Change in October WAPE when training on 263 zones instead of five. Negative values favor broader training.",
)
for i, t in enumerate(sizes):
    put(416 + 289 * i, 201, f"{t} trees", 20, ink, "hebo", 0.5)
for j, d in enumerate(depths):
    y = 219 + 72 * j
    put(50, y + 40, "Depth " + str(d), 21, ink, "hebo")
    for i, t in enumerate(sizes):
        x = 276 + 289 * i
        delta = float(data["original_five", d, t]["wape"]) - float(
            data["five", d, t]["wape"]
        )
        color = colors[1] if delta < 0 else colors[0]
        page.draw_rect(
            (x, y, x + 280, y + 64),
            fill=tuple(1 - (1 - v) * min(0.55, 0.09 + abs(delta) / 13) for v in color),
            color=None,
        )
        put(x + 140, y + 41, f"{delta:+.3f} pp", 24, ink, "hebo", 0.5)
put(
    48,
    550,
    "Each cell compares the same depth and tree count on the same October observations.",
    19,
)
put(
    48,
    584,
    "pp = percentage points. The category bin limit is 32 for five zones and 266 for the broader model.",
    17,
    muted,
)
finish("matched")
with (root / "paired-zone-days.csv").open() as f:
    pairs = list(csv.DictReader(f))
assert len(pairs) == 12 * 31 * 5
start(
    "Does the five-zone advantage persist?",
    "Both models forecast the same 3,720 zone-hours. A positive gap means lower MAE for the five-zone model.",
)
positions = [50, 235, 420, 610, 752, 944, 1135]
for i, t in enumerate(
    (
        "Depth",
        "Trees",
        "Five-zone MAE",
        "All-zone MAE",
        "Gap",
        "Days won / 31",
        "Zones won / 5",
    )
):
    put(positions[i], 188, t, 16, muted, "hebo", int(i > 0))
line(48, 200, 1149, 200, ink)
summary = []
for j, (d, t) in enumerate((d, t) for d in depths for t in sizes):
    part = [r for r in pairs if int(r["depth"]) == d and int(r["trees"]) == t]
    assert len(part) == 155

    def diff(z):
        return float(z["wide"]) - float(z["five"])

    def wins(key):
        return sum(
            sum(diff(z) for z in part if z[key] == v) > 0
            for v in set(z[key] for z in part)
        )

    a = float(data["five", d, t]["mae"])
    b = float(data["original_five", d, t]["mae"])
    gap = b - a
    assert math.isclose(gap, sum(map(diff, part)) / 155, abs_tol=1e-7)
    summary.append((d, t, a, b, gap, wins("day"), wins("zone")))
    y = 224 + j * 28
    if gap < 0:
        page.draw_rect((47, y - 19, 1150, y + 6), color=None, fill=(0.84, 0.92, 0.91))
    for i, v in enumerate(
        [
            str(d) if j % 3 == 0 else "",
            str(t),
            f"{a:.3f}",
            f"{b:.3f}",
            f"{gap:+.3f}",
            str(wins("day")),
            str(wins("zone")),
        ]
    ):
        put(positions[i], y, v, 17, ink, "hebo" if i == 4 else "helv", int(i > 0))
    if j % 3 == 2:
        line(47, y + 7, 1149, y + 7)
put(
    48,
    588,
    "Wins count dates or zones with lower mean absolute error for the five-zone model. Shading marks lower pooled MAE for broader training.",
    15,
    muted,
)
finish("consistency")
with (root / "matched.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "depth",
            "trees",
            "five_mae",
            "wide_mae",
            "wide_minus_five",
            "days_five_better",
            "zones_five_better",
        ]
    )
    w.writerows(summary)
start(
    "Can a trivial forecast look accurate?",
    "Predicting zero for every hour gets many quiet hours exactly right, yet misses every recorded pickup.",
)
with (root / "zero-check.csv").open() as f:
    zero = list(csv.DictReader(f))
for i, name in enumerate(
    ["Busiest five", "All named zones", "Other 258", "Quietest 113"]
):
    y = 250 + i * 60
    if i == 0:
        for x, t in [
            (50, "Training rank group"),
            (359, "Hours with zero pickups"),
            (899, "Zero MAE"),
            (1145, "Historical MAE"),
        ]:
            put(x, 193, t, 17, muted, "hebo", int(x > 800))
        line(46, 210, 1150, 210, ink)
    r = zero[i]
    pct = float(r["exact_match_pct"])
    put(50, y, name, 20, ink, "hebo")
    page.draw_rect((359, y - 18, 359 + pct * 3.2, y + 3), fill=colors[0], color=None)
    put(745, y, f"{pct:.2f}%", 19, ink, "hebo", 1)
    put(899, y, f"{float(r['zero_mae']):.3f}", 19, ink, "helv", 1)
    put(1145, y, f"{float(r['historical_mae']):.3f}", 19, ink, "helv", 1)
put(
    49,
    501,
    "For the busiest five, only 8 of 3,720 observations were zero. A zero forecast has 100% WAPE in every group above.",
    18,
)
put(
    49,
    540,
    "In the quietest 113 zones, predicting zero beats the historical mean on MAE while missing every positive count.",
    18,
)
put(
    49,
    578,
    "For those locations, also evaluate errors during active hours and how often actual pickup activity goes undetected.",
    18,
    muted,
)
finish("zero-check")
pdf.save(root / "capacity-sweep.pdf", deflate=True, garbage=4)
