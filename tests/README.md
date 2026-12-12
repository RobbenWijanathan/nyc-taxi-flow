# Verification

Use the same Python/Spark/Java environment as the notebook:

```bash
python -m unittest discover -s tests -v
```

The tests use small in-memory Spark fixtures and temporary output directories, independent of the full dataset. They cover invalid dates/numbers, quality-rule precedence, unknown passengers and zones, a partitioned Parquet round trip, zero-filled hours, historical feature timing, and correct evaluation of integer-count baselines.

The leakage test changes the target and future observations and checks that features at or before that hour remain unchanged. It also checks exact lag positions and the rolling-average boundary.

The full notebook performs integration checks on actual data: source-year audit, duplicate/quality row reconciliation, date coverage, common temporal split boundaries, and prediction equivalence after saving/loading the fitted Spark pipeline.
