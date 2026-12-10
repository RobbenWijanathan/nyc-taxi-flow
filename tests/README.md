# Future tests

No tests or fixtures are implemented in this scaffold.

As pipeline behavior is developed, use Python's standard-library `unittest`,
small in-memory Spark DataFrames, and `pyspark.testing` assertions. Keep tests
independent of the full source dataset and use temporary output directories.

Cover schema and year validation, quality rules, transformations, zone joins,
output behavior on repeat runs, feature leakage, and model save/load behavior
when those features exist. Do not commit generated fixtures or trained models.

No extra testing dependency is needed for this starting point.
