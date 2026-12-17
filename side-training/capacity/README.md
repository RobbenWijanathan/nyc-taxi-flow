# NYC Taxi Flow — GBT capacity study

The 50-tree, depth-9 fit had the lowest pooled October error among the six 263-location configurations. Its MAE fell 46.73% relative to the prior GBT and 14.25% relative to historical averages. It beat the prior GBT in 259 zones and beat historical averages in 116. The largest absolute gains occurred in busy locations. The other 147 locations favored the baseline.

## Controlled comparison on 263 named locations

Hold fixed the August–September training data (385,032 zone-hours), October evaluation (195,672 zone-hours), seed 42, 266 bins, six input features and nonnegative clipping. The 15-tree depth-3 scores come from the previous named run. MAE and RMSE are pickups per zone-hour. WAPE is total absolute error divided by pickup volume. Wins count locations with strictly lower MAE than historical averages.

| Trees | Max depth | MAE | RMSE | WAPE | Wins | MAE on original five |
|---|---:|---:|---:|---:|---:|---:|
| Historical average | — | 5.789 | 18.790 | 25.98% | — | 51.68 |
| 15 | 3 | 9.318 | 28.044 | 41.82% | 5 | 79.85 |
| 50 | 3 | 7.792 | 23.407 | 34.97% | 2 | 67.75 |
| 15 | 6 | 6.647 | 20.316 | 29.83% | 43 | 60.74 |
| 50 | 6 | 5.524 | 17.129 | 24.79% | 63 | 49.95 |
| 15 | 9 | 5.309 | 16.602 | 23.83% | 73 | 47.82 |
| 50 | 9 | 4.963 | 15.863 | 22.28% | 116 | 47.07 |

## Where the gains came from

Ranked by training volume. Each zone contributes 744 October hours. The bins below are descriptive.

| Ranks | Baseline MAE | 50 trees, depth 9 MAE | Wins |
|---|---:|---:|---:|
| 1–5 | 51.6818 | 47.0671 | 5/5 |
| 6–50 | 22.0317 | 17.9375 | 45/45 |
| 51–150 | 2.3637 | 2.2567 | 56/100 |
| 151–263 | 0.3203 | 0.3293 | 10/113 |

The mean rewards reductions measured in pickups. A large improvement in one busy location can outweigh many tiny losses elsewhere. Counting zone wins answers a different question. Depth helped at both tree counts. More trees helped pooled MAE at each tested depth. These findings support model capacity as a contributor to the original performance gap.

## Additional fits using 50 trees and depth 6

These were separate training runs at the first configuration to beat the baseline. The original five-zone fit retained 32 bins. The all-ID fit retained 266 bins and includes 264 (unknown) and 265 (outside NYC). The five-zone model here differs from the 263-zone model evaluated on its five busiest zones above.

| Training and test scope | Baseline MAE | Prior GBT MAE | New MAE | New RMSE | New WAPE |
|---|---:|---:|---:|---:|---:|
| Five zones | 51.68 | 63.80 | 47.17 | 68.95 | 21.14% |
| All 265 IDs | 5.760 | 9.223 | 5.525 | 17.192 | 24.95% |

October was already examined and used to compare settings. These are exploratory results. Freeze the candidate and evaluate it on an untouched later period before claiming a future advantage. No production benefit or long-term optimality was measured.

## Files and verification

The trial and scope directories contain fitted Spark pipelines, October predictions in Parquet, scores.json and per-zone CSVs. The pipeline needs the same features and external zero clipping as the previous run. Each metrics array is MAE, RMSE, WAPE percent. Verify from the project root with:

    python side-training/capacity/verify.py trial
    python side-training/capacity/volume.py

The first check recomputes pooled metrics from zone summaries and compares volumes and historical errors with the prior named control. The second checks the extra fits against their matching prior controls. Both passed. For fresh runs use the same Docker image and dependency cache described one directory up and unused names:

    ./side-training/capacity/run.ps1 trial2
    ./side-training/capacity/scope.ps1 scope2

Data and cached dependencies mount read-only. Only this capacity folder is mounted writable. No changes to prior runs are required.
