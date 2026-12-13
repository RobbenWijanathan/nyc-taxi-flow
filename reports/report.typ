#set document(title: "NYC Taxi Flow: 2026 Yellow Taxi Records")
#set page(paper: "a4", margin: (x: 18mm, y: 17mm), numbering: "1 / 1")
#set text(font: "Libertinus Serif", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.45em)
#set heading(numbering: "1.")
#show heading: set text(fill: rgb("1d4ed8"))
#show figure.caption: set text(size: 9pt)
#set table(inset: 5pt, stroke: 0.4pt + luma(180))
#let r = json("metrics.json")
#let num(x, digits: 2) = calc.round(x, digits: digits)
#let million(x) = [#num(x / 1000000) million]
#let percent(a, b) = num(100 * a / b)
#let best-month = r.monthly_demand.sorted(key: x => x.pickups_per_day).last()
#let long = r.distance_summary.last()
#let route = r.top_cross_zone_flows.first()
#let days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
#let baseline = if r.chosen_baseline == "previous_week" { "Same hour last week" } else { "Previous hour" }
#let change = if r.mae_reduction_percent >= 0 { "reduces" } else { "increases" }
#let worst = r.zone_errors.first()

#text(size: 22pt, weight: "bold")[NYC Taxi Flow]
#v(3pt)
#text(size: 11pt)[2026 Yellow Taxi records: ETL, exploration, and hourly forecasting]

= Objective and dataset
This project asks when and where recorded taxi activity is highest and whether
past pickup counts can predict the next hour. It uses all #r.months.len() local
monthly files, covering #r.months.first() through #r.months.last(), plus the TLC
taxi-zone lookup. This is not a full-year study. PySpark handles extraction,
cleaning, aggregation, and machine learning; Matplotlib draws summary figures.

= ETL pipeline
Files are cast to a common schema before union; the optional e-hail source is
null in earlier files. NYC wall-clock timestamps are kept as `timestamp_ntz`.
The pipeline checks actual pickup years, removes identical analytical records,
and saves a normalized Parquet checkpoint. With no trip ID, deduplication cannot
reliably identify every repeated physical journey.

#table(
  columns: (2fr, 1fr, 1fr),
  table.header([*Stage*], [*Records*], [*Share of input*]),
  [Source records], million(r.raw_records), [100%],
  [Cleaned paid trips], million(r.cleaned_records), [#percent(r.cleaned_records, r.raw_records)%],
)

Paid-trip analysis keeps 1-180 minutes, 0.05-100 miles, speed at most 80 mph,
fare USD 0.01-500, and total charge USD 0.01-1,000. Each rejection receives its
first failing reason. These fixed limits define ordinary paid trips; they do
not prove that every excluded journey is an error. Exactly #r.duplicate_records
identical records were removed. Invalid distance and duration account for
#million(r.quality_counts.at("invalid_distance") + r.quality_counts.at("invalid_duration"))
rejections after earlier checks.

Unknown passenger counts remain null (#percent(r.trip_summary.unknown_passengers,
r.cleaned_records)% of cleaned trips). Unknown zones stay visible. Taxi zones
are joined for both trip ends, and cleaned trips are saved as Parquet partitioned
by pickup month. Row counts are reconciled after reading the saved data.

#figure(image("figures/02_peak_hours_and_duration.png", width: 100%),
  caption: [Mean pickups per observed weekday-hour, and median duration within a fixed 2-3 mile distance band.])

The highest mean occurs on #days.at(r.peak_hour.weekday) at #r.peak_hour.hour:00.
Weekday 2-3 mile journeys have median durations ranging from
#num(r.weekday_duration_range.first(), digits: 1) to
#num(r.weekday_duration_range.last(), digits: 1) minutes across hours.
Time of day matters even within a similar distance band, although routes and
other conditions can also differ.
Medians use Spark's approximate percentiles.

#pagebreak()
= What the data show
#best-month.month has the highest mean daily pickup count
(#num(best-month.pickups_per_day, digits: 0)). Monthly comparisons use daily
averages to account for different month lengths. Demand counts include valid
pickup records before fare or duration cleaning, so later journey outcomes do
not select the forecasting population.

#figure(image("figures/03_distance_and_charges.png", width: 100%),
  caption: [Trip volume and recorded passenger charges by distance.])

Trips of 10+ miles represent #percent(long.trips, r.cleaned_records)% of cleaned
trips but #percent(long.charges, r.trip_summary.recorded_charges)% of recorded
charges. Cleaned trips total USD #num(r.trip_summary.recorded_charges / 1000000000,
digits: 3) billion in charges. This includes taxes, fees, and recorded tips,
omits cash tips, and is not driver income.

#r.top_pickup_zones.first().pickup_zone leads the named pickup zones, with
#million(r.top_pickup_zones.first().trips) cleaned trips. The busiest cross-zone
route is #route.pickup_zone to #route.dropoff_zone (#route.count records).
JFK and LaGuardia pickups have different distance and charge distributions from
other pickups; this is a difference in trip mix, not a measured airport price effect.

= Forecast design and results
At the start of hour `t`, predict pickup records during that hour in the
#r.selected_zone_ids.len() zones chosen by training-period volume. Features are
zone, calendar cycles, counts at `t-1`, `t-24`, and `t-168`, and the mean of the
previous 24 hours. Current-hour counts, fares, distance, and drop-offs are excluded.
Zero hours are filled only within the loaded period after checking for missing
source months and dates. The first week supplies lag history.

The first 70% of covered days train the model, the next 15% select it, and the
last 15% test it. Training ends before #r.train_end_exclusive.slice(0, 10);
testing starts on #r.validation_end_exclusive.slice(0, 10). The indexer and
regressor fit only on training data. Two 30-tree gradient boosted models
(depths 3 and 5) and two simple baselines are compared by validation MAE.
No test result changes the selection.

#table(
  columns: (2.2fr, 1fr, 1fr, 1fr),
  align: (left, right, right, right),
  table.header([*Final test*], [*MAE*], [*RMSE*], [*WAPE*]),
  [#baseline], [#num(r.baseline_test.mae)], [#num(r.baseline_test.rmse)], [#num(r.baseline_test.wape_percent)%],
  [GBT, depth #r.chosen_depth], [#num(r.gbt_test.mae)], [#num(r.gbt_test.rmse)], [#num(r.gbt_test.wape_percent)%],
)

MAE and RMSE are pickups per zone-hour. WAPE is total absolute error divided by
total pickups, avoiding division by individual zero-count hours. The GBT #change
test MAE by #num(calc.abs(r.mae_reduction_percent))% relative to the selected
baseline. Its mean prediction bias is #num(r.gbt_test.bias).

#pagebreak()
= Interpretation and conclusion
#figure(image("figures/05_forecast_diagnostics.png", width: 100%),
  caption: [Rolling one-hour forecasts in the first test week, and test error by local hour.])

The forecast follows the recurring daily pattern but still misses some peaks.
The selected zones cover #num(r.test_mapped_pickup_coverage_percent)% of mapped
test pickups, so performance does not describe every zone. Recent demand and
weekly history are important model inputs; split importance is descriptive,
not causal. #worst.Zone has the largest zone-level MAE (#num(worst.mae)
pickups/hour), alongside mean demand of #num(worst.mean_pickups). Large absolute
errors should be interpreted alongside the usual activity level.

The project produces a cleaned dataset with clear quality checks, useful summaries of demand
and trip mix, and a tested forecasting model. Time and location are useful
starting points for allocation analysis. These observations do not show that
moving more taxis to a particular area would increase earnings. The saved model
is reloaded and checked against the original predictions.

== Limitations and next steps
Pickup records are not passenger totals or unmet demand. Data cover only the
loaded months; unusual valid trips may fail the cleaning limits. Records on every
date do not guarantee complete vendor reporting, and unknown passenger counts
cannot support reliable passenger totals.

Evaluation rolls forward one hour at a time using earlier observations in the
validation and test periods. It assumes a timely pickup feed; monthly TLC files
and later corrections do not supply a live feed. The 24-bin
wall-clock grid cannot distinguish repeated daylight-saving hours. Weather,
holidays, events, and taxi supply are absent. One holdout does not establish
year-round performance. Later work should test new months, reporting delays,
and several rolling time cutoffs before operational use.

== Reproducibility and sources
The executed notebook records input SHA-256 hashes, the seed, library versions,
split dates, validation comparisons, and final metrics in `metrics.json`.
All record processing stays in Spark; only small summaries reach Python for
plotting. Run the project with `python -m nyc_taxi_flow.pipeline`.

#set text(size: 9pt)
- #link("https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page")[NYC TLC: Trip Record Data and Yellow Taxi data dictionary]. Local source files are preserved; no byte-for-byte comparison with the publisher is claimed.
- #link("https://spark.apache.org/docs/4.3.0/ml-guide.html")[Apache Spark 4.3: MLlib guide].
