# Does specializing in high-volume zones help as capacity increases?

The comparison uses two training scopes. The narrow fit uses the five locations with the largest August–September pickup totals. The wide fit uses all 263 named taxi locations, including Newark Airport. IDs 264 and 265 are aggregate unknown and outside-NYC codes and are excluded from both. The five zones are Upper East Side North, Upper East Side South, Midtown Center, JFK Airport and Penn Station/Madison Sq West. Their 1,383,724 pickups represent 19.22% of training pickups among named zones.

## Design

Cross 15, 50 and 100 trees with maximum depths 3, 6, 9 and 11 for each training scope. Within each pair, compare October mean absolute error (MAE) on the identical 744 hours in each of the five busiest zones. The signed gap is the wide model's MAE minus the narrow model's MAE. Positive means specializing helped. The five-zone training grid has 7,320 rows. The broader grid has 385,032. Each uses the same 61 days, so adding 258 zones adds locations without adding history for the busiest five.

The full 263-zone October scores answer a separate question about performance over the wider network. Never compare their raw MAE to the five-zone-only MAE as evidence of a training-scope effect. No five-zone model was tested on unseen zones. The paired results use the same forecasts as the all-zone report, restricted to the five overlapping locations.

Each GBT uses the project features, seed 42, original monthly cutoff and nonnegative clipping. We compare against a training mean by zone, hour and weekend status. Spark needs sufficient bins for its categorical location index. The standard narrow and wide limits are 32 and 266. Two additional five-zone fits with 266 bins reproduced every narrow-model prediction exactly at 15 trees/depth 3 and 100 trees/depth 9. Other pairs do not have separate bin controls.

## What the 90% target means

We interpret the target as at most 10% weighted absolute percentage error (WAPE), the sum of absolute errors divided by the total number of observed pickups, times 100. The complement of WAPE is not the percentage of correct predictions. MAE and root mean squared error (RMSE) use pickups per zone-hour. RMSE gives more influence to large errors.

With only location and recurring calendar features, each model must give the same answer for all occurrences of a particular zone, weekday and hour. JFK on Thursday at 18:00, for example, recorded 260, 274, 307, 320 and 331 pickups in sorted order that October. Even if a forecast could use the October values, its minimum absolute error sum is 117 at the median, 307.

A median minimizes the sum of absolute deviations because shifting the prediction toward the middle reduces the distance to at least as many observations as it increases. Summing the best possible errors across 44,184 groups gives 500,011 / 4,359,669 = 11.47% WAPE. Thus no tree count or depth can attain 10% across these 263 zones on this October data using only those inputs. For the busiest five, the retrospective floor is 67,789 / 830,256 = 8.16%. This is an optimistic bound, not a forecast or evidence that any particular model size will reach 10%. The October values were used only for this diagnostic and scoring. To distinguish weeks, test information known at forecast time, such as holiday schedules or recent counts under a rolling forecast design.

## Scientific scope

This is an exploratory sensitivity analysis. Matched tests answer whether the five-zone advantage persisted across these settings in October. October already informed this research direction. The settings share training and test rows, so counting wins is descriptive. The 12 pairs are not independent replications. Differences of a few hundredths of a pickup do not establish a practical advantage. The design changes training volume and mix together. It cannot prove that more data generally hurts or identify one causal mechanism.

For confirmation, define a practical difference threshold before running a new evaluation. Fix the forecast horizon, use earlier rolling windows to select settings independently for each scope and reserve later months. Pair errors by timestamp and zone and estimate uncertainty using blocks of adjacent dates. For a broader claim, replicate with other training-selected cohorts and activity levels. To separate the effect of diversity from the number of records, compare equal-sized training samples and consider a model weighting busy zones more heavily.


## Does a trivial predictor look good?

The five busy locations are a deliberately selected population, not a random sample. This is appropriate for an operational question about these locations if the same training-only selection rule is applied before evaluation. It does not justify citywide claims. The scope-sensitivity hypothesis was posed after inspecting some October results, so even this matched comparison needs confirmation on fresh dates.

A disease classifier can obtain high accuracy by predicting absence when almost everyone is healthy. Here the target is a count. The analogous checks are an always-zero count and a zone-specific training average with no time effects. In October, always zero was exactly right for 8 of 3,720 hours in the five busy zones (0.22%), 88,746 of 195,672 across all named zones (45.35%), and 68,428 of 84,072 in the 113 quietest (81.39%). Always predicting at least one ride would classify 99.78% of busy-zone hours correctly as active, but that says nothing about whether the count is close.

The zero forecast misses every pickup, hence 100% WAPE in all these groups. It nevertheless beat the time-specific historical mean on MAE in 104 locations. Under absolute error, a median forecast is optimal for a given distribution. A zero median can be appropriate for highly sparse counts. It may be inappropriate for detecting activity. If the operational objective includes serving low-volume areas, assess errors on positive counts and define a threshold and missed-activity cost before the next test.

Using each zone's own August–September average at every hour gave five-zone MAE 139.82 and WAPE 62.65%. The time-specific baseline achieved 51.68 and 23.16%. All-zone results for the constant zone mean were 13.36 and 59.94%. Time information has value beyond selecting places with high volume.

## Sweep findings

For the five busiest zones, specialized training had lower MAE in 9 of 12 capacity pairs. Its advantage did not persist. At 15 trees and depth 3, narrow training won on 26 days and reduced MAE by 16.049 pickups per zone-hour. At 100 trees and depth 9, wide training won on 20 days but reduced MAE by only 0.062. All three reversals are smaller than 0.07 pickups per zone-hour. A consistent local advantage at low capacity and near convergence at high capacity is a more defensible description than saying that additional training data always hurts.

Lowest observed WAPE for each scope:

- 263 trained and tested on 263: 21.963% at 50 trees and depth 11. The original 15-tree depth-3 score was 41.820%. Increasing to 100 trees at depth 11 slightly worsened the result.
- Five trained and tested on five: 21.060% at 15 trees and depth 9, compared with 28.587% originally.
- 263 trained and tested on those five: 21.039% at 100 trees and depth 9, compared with 35.778% originally.

These minima were chosen after observing October. Use matched.csv for the direct comparisons at equal capacity. Scores are rounded for display only.

## Artifacts and checks

capacity-sweep.pdf and the six PNG charts are generated by charts.py. sweep.csv contains four evaluation slices per setting: named (263 on 263), five (five on five), original_five (263 on five), others (263 on the other 258). The source column identifies the Spark pipeline relative to side-training. matched.csv gives daily and zone win counts. paired-zone-days.csv contains the 1,860 matched zone-day results. All models use the 2026 project files.

The scripts assume the existing side-training runtime cache and earlier saved fits. From this directory, run python reconcile.py, python bound.py trial, python zero.py and python charts.py to check and redraw the completed study. Charts require PyMuPDF. pairs.ps1 created paired-zone-days.csv from saved Parquet predictions and refuses to overwrite it. Both pooled MAEs were checked against the matched daily data at all 12 settings.

For reproduction in a fresh capacity-plus directory with the same parent dependencies and earlier results, the additional fitting commands are ./run.ps1 trial, ./complete.ps1 extra, ./busy.ps1 busy, ./control.ps1 control and ./counter.ps1 counter. The counter check needs trial and busy complete. Then run reconcile.py before pairs.ps1. Training scripts require fresh output directories. Historical data, dependencies and previous runs were mounted read-only when required.
