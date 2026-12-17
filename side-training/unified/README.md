# NYC Taxi Flow · Global versus five specialist models

**October result.** Giving each specialist a full tree allocation helped most at shallow depths. Specialists achieved lower mean absolute error (MAE) in 10 of 12 comparisons under that rule. With the same total trees distributed evenly, the global model won 11 of 12. The exception was 15 total trees at depth 3. Neither approach showed a substantial advantage over the detailed calendar average at its best setting.

## Design and coverage

We forecast hourly recorded yellow taxi starts using August–September 2026 (385,032 zone-hours) for training. Both strategies cover every one of the same 195,672 October zone-hours, including zeros. The target totals are 7,200,261 and 4,359,669 pickups respectively. IDs 1–263 are included. Unknown and outside codes 264–265 are excluded. Each specialist handles only its assigned zones. One forecast enters the pooled score for each observation.

We ranked by training pickups descending, breaking ties by ascending location ID. Groups A–E use ranks 1–5, 6–25, 26–75, 76–150 and 151–263. These proposed cutoffs are fixed for this study. The comparison tests the entire grouping strategy. A random grouping control would be needed to isolate the benefit of volume-based grouping from splitting into smaller tasks.

## All-zone MAE in pickups per zone-hour

Lower is better. For a global model with N trees, the third result column gives each specialist N/5 trees. The middle result column allows five times as many trees across the whole system. Each prediction passes through a single model.

| Depth | N | Global | Specialists, N each | Specialists, N total |
|---:|---:|---:|---:|---:|
| 3 | 15 | 9.31760 | 7.76550 | 8.79968 |
| 3 | 50 | 7.79197 | 6.50940 | 8.10162 |
| 3 | 100 | 6.93379 | 5.98629 | 7.52722 |
| 6 | 15 | 6.64676 | 5.76043 | 6.65427 |
| 6 | 50 | 5.52402 | 5.15127 | 6.02620 |
| 6 | 100 | 5.22715 | 4.98810 | 5.57380 |
| 9 | 15 | 5.30928 | 5.02118 | 5.36424 |
| 9 | 50 | 4.96349 | 4.89918 | 5.11436 |
| 9 | 100 | 4.90127 | 4.89672 | 4.97441 |
| 11 | 15 | 4.96300 | 4.90588 | 5.01699 |
| 11 | 50 | 4.89353 | 4.90008 | 4.92336 |
| 11 | 100 | 4.89774 | 4.90344 | 4.89846 |

## Does the best configuration change the conclusion?

| Forecast | MAE | Root mean squared error | Absolute error / pickups | Signed error / pickups |
|---|---:|---:|---:|---:|
| Always zero | 22.2805 | 65.3023 | 100% | −100% |
| Zone, hour and weekday/weekend average | 5.7886 | 18.7897 | 25.98% | −16.07% |
| Zone, hour and specific day of week average | 4.9037 | 15.7927 | 22.01% | −15.22% |
| Global, depth 11, 50 trees | 4.8935 | 15.7801 | 21.96% | −15.22% |
| Specialists, depth 9, 100 trees each | 4.8967 | 15.7887 | 21.98% | −15.22% |

The best global MAE was 0.065% below the best specialist MAE and 0.21% below the specific-day average. The best equal-budget specialist entry, depth 11 with 20 trees each, scored 4.89846. These are small differences. Systematic underprediction of roughly 15% of total pickups is a larger practical issue. Average daily pickups rose from 118,037 to 140,634. The models cannot distinguish weeks or adjust to changing activity levels.

## Group results at each strategy's best overall MAE setting

The settings above are fixed across groups. These are separate best settings for each strategy, not an equal-resource comparison. See comparison.csv for every matched pair.

| Group | October rows | Global MAE | Specialist MAE | Day-of-week MAE | Zero MAE |
|---|---:|---:|---:|---:|---:|
| A | 3,720 | 46.9923 | 47.0175 | 47.0177 | 223.1871 |
| B | 14,880 | 25.7193 | 25.7373 | 25.7456 | 137.7341 |
| C | 37,200 | 7.9208 | 7.9171 | 7.9341 | 35.5465 |
| D | 55,800 | 1.4050 | 1.4133 | 1.4246 | 2.4119 |
| E | 84,072 | 0.3207 | 0.3199 | 0.3197 | 0.2738 |

In E, 81.39% of hours were empty. Zero wins MAE but misses all pickups. During active hours it misses 1.4713 on average versus 1.0494 global and 1.0536 specialist. Active-hour error conditions on the realized outcome, so it supplements the full-grid score. Pooled MAE weights each observation equally. Many small gains may be outweighed by a few large losses.

## Fit and resources

At 15 trees, increasing global depth from 3 to 11 reduced both train and October MAE, consistent with underfitting. At depth 11, increasing from 50 to 100 lowered global train MAE from 3.9255 to 3.9047 while October MAE rose from 4.8935 to 4.8977. Specialist train MAE fell from 3.8993 to 3.8964 while October rose from 4.9001 to 4.9034. These tiny reversals suggest diminishing returns and possible mild overfitting. The month-to-month gap alone does not prove overfitting.

At depth 11 with 100 trees each, global versus combined specialist node counts were 341,092 and 1,192,836. With 20 trees each the five specialists totaled 236,786 nodes. Tree budget does not equate node counts, inference cost or memory. Node count measures structural size. Fitted model binaries were not retained.

| Depth | Global fit seconds | Sum of specialist fit seconds |
|---:|---:|---:|
| 3 | 76 | 187 |
| 6 | 149 | 397 |
| 9 | 524 | 1,618 |
| 11 | 1,849 | 4,507 |

Only full 100-tree fits were timed. These are approximate elapsed fit times excluding preprocessing and scoring. Concurrent workers, different driver heaps and machine load affect timing. Sums are not end-to-end latency or CPU time.

## Reproduction and checks

Run run.ps1 one and run.ps1 two from this directory with the existing cached Spark image and NumPy dependencies. Completed forecast files are reused. For a clean run use a fresh output directory structure. Group B was computed separately and included with worker two.

Each scope and depth used one Spark GBTRegressor fit with 100 trees, seed 42, maxBins 266, categorical zone, hour and weekday sine/cosine features and weekend flag. Boosting adds trees sequentially. We scored the first 3, 10, 15, 20, 50 and 100 trees with their original weights, clipping forecasts below zero. These are 24 fits with nested checkpoints. The original 15, 50 and 100 tree scores for global, specialist A and global evaluated on A agree within 0.000000001 MAE. These checkpoints are dependent.

Run score.ps1 then python verify.py from here. Forecast tables use a unique zone and hour-of-week key because all predictors repeat weekly. Actual counts are indexed by hours since August 1. Scoring expands the forecasts to each actual hour and checks coverage and totals. Independent verification rebuilt all 24 paired MAEs from the compressed tables and checked pooled metrics against group totals.

- one/zones.csv records membership and counts. one/actual contains hourly labels. G indicates the global model.
- comparison.csv reports both comparisons overall and by group. Negative delta favors specialists. Positive reduction_pct favors specialists.
- metrics.csv includes training MAE, October MAE, RMSE, WAPE, signed bias and errors on active and empty hours.
- daily.csv reports paired daily MAE differences. checks.csv reconciles previous results. cost.csv records node counts and timing.

October has been used repeatedly for comparisons and selection. These results are exploratory. Calendar-based models see only eight or nine training observations per specific weekly slot. One month cannot establish robustness to seasonal changes. Freeze group boundaries, capacity and metrics before evaluating future months. Include the specific-day average and test whether recent counts available at forecast time reduce the shared shortfall.
