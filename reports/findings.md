# Computed findings: NYC Yellow Taxi 2026

Coverage: 2026-01 through 2026-10 (304 days, 10 source files). This is not a full-year analysis.

- **Data quality:** 37,945,493 input records; 7 identical analytical records removed; 35,729,689 plausible paid trips retained (94.16%). Passenger count remains unknown in 25.89% of cleaned trips.
- **Demand:** 2026-10 leads in mean daily pickups (140,841); the largest weekday-hour average occurs on Thursday at 18:00 (10,206 pickups).
- **Travel time:** weekday 2-3 mile trips have median durations of 10.6-20.3 minutes across pickup hours. Staffing or travel-time advice should consider time of day as well as distance.
- **Recorded charges:** cleaned trips account for $1,092,128,389. The 10+ mile band contributes 7.8% of trips and 20.9% of recorded charges. These totals include taxes/fees, omit cash tips, and do not measure driver profit.
- **Geography:** Upper East Side South leads mapped pickup zones (1,605,243 cleaned trips). The busiest cross-zone route is Upper East Side South to Upper East Side North (234,069 cleaned trips). High-volume areas are useful candidates for focused allocation analysis; this study does not prove where additional taxis would increase earnings.
- **Prediction:** depth-5 GBT reduced test MAE by 14.9% versus the validation-selected `previous_week` baseline. Test MAE: 21.18 pickups/zone-hour; RMSE: 31.51; WAPE: 12.93%. Baseline MAE: 24.90. The approach selected by validation was `gradient_boosted_trees`.
- **Scope:** the 20 training-selected zones cover 56.7% of mapped test pickups. Results do not establish performance in low-volume or unseen zones.

## Limitations and next steps

This is observational analysis of recorded, served taxi activity. It excludes unloaded months and applies explicit scope limits to trip analysis; legitimate unusual trips may be removed. No trip ID is supplied, so duplicate handling is limited to identical analytical records. Recorded pickup counts are not passenger counts, unmet demand, or a measure of the entire transport market. Missing passenger counts are not imputed for those claims.

The forecast is retrospective and rolls forward one hour at a time, assuming earlier pickup counts are available promptly. TLC monthly publication and reporting corrections do not supply that operational feed. Records on every date do not prove complete vendor reporting: undetected partial reporting gaps could also produce zero counts. NYC wall-clock timestamps cannot distinguish repeated daylight-saving hours; the hourly grid uses 24 recorded clock-hour bins per day. No weather, holidays, events, traffic feed, or supply information is included. One chronological holdout cannot establish year-round stability. Tree importance is descriptive, not causal.

Next steps: validate later months without retuning on this test period; add holiday/weather information known at forecast time; evaluate multiple rolling-origin cutoffs and reporting-delay scenarios; and compare zone-specific errors before considering a live operational use.
