# NYC Taxi Flow

Project scaffold for a batch ETL pipeline and machine learning on the **2026 NYC
Yellow Taxi** dataset. Data processing will use PySpark DataFrames / Spark SQL;
machine learning will use the DataFrame API in `pyspark.ml`.

**Status: scaffold only.** Python modules contain documentation placeholders.
There is no runnable pipeline, configuration loader, data transformation, or model
implementation yet. The prediction target and model will be chosen during development.

## Repository layout

```text
nyc-taxi-flow/
|-- configs/
|   `-- project.example.toml     # Configuration template; not loaded yet
|-- dataset/                    # Original inputs, included in Git
|   |-- README.md               # Inventory and source reference
|   |-- data_dictionary_trip_records_yellow.pdf
|   |-- taxi_zone_lookup.csv
|   `-- yellow_tripdata_2026/    # Existing January-October Parquet files
|-- src/nyc_taxi_flow/
|   |-- spark.py                # Future Spark session setup
|   |-- pipeline.py             # Future batch orchestration
|   |-- etl/                    # Extract, transform, quality checks, load
|   `-- ml/                     # Features, training, evaluation, prediction
|-- tests/                      # Future test guidance; no tests implemented
|-- docs/pipeline.md            # Planned stages and decisions still to make
|-- data/                       # Generated bronze/silver/gold/features; ignored
|-- artifacts/                  # Generated models/metrics/predictions; ignored
|-- pyproject.toml              # Package metadata; src layout
`-- requirements.txt            # Single source for runtime dependencies
```

Only `.gitkeep` placeholders are committed inside `data/` and `artifacts/`.

## Prerequisites

- Python **3.11-3.14**; select the intended interpreter before creating the virtual environment.
- JDK **17 or later**, with `JAVA_HOME` set to the JDK installation directory and
  its `bin` directory on `PATH`. JDK 17 or 21 is a suitable baseline.
- Git for committing and pushing the repository.

The runtime dependency is pinned to [PySpark 4.3.0](https://pypi.org/project/pyspark/4.3.0/).
The `ml` extra installs NumPy as a dependency required by Spark MLlib; application
ETL and ML code should use PySpark APIs. No pandas, scikit-learn, or separate ETL
framework is declared. See the [official PySpark installation requirements](https://spark.apache.org/docs/4.3.0/api/python/getting_started/install.html).

## Local setup

Run these commands from the repository root. They are setup instructions; this
scaffolding change does not install dependencies or start Spark.

Windows PowerShell (activation is optional with explicit interpreter paths):

```powershell
python --version
java -version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
Copy-Item configs/project.example.toml configs/project.local.toml
```

macOS / Linux:

```bash
python3 --version
java -version
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install --no-deps -e .
cp configs/project.example.toml configs/project.local.toml
```

`project.local.toml` is ignored by Git. Its values are a template for later
development, and no module reads it yet. All example paths are relative to the
repository root. No `.env` loader is required at this stage.

Java must be available before Spark can run. On Windows, if native Hadoop
filesystem support is required later, use WSL2 or a verified Hadoop distribution
compatible with Spark rather than adding downloaded executables to this repository.

## Dataset and Git policy

The original Parquet files, zone lookup CSV, data dictionary PDF, and dataset README
are intentionally included in Git. The current files are preserved in place. See
[the dataset inventory](dataset/README.md) for coverage and provenance notes.

`.gitignore` excludes virtual environments, local configuration, secrets, editor
settings, caches, logs, Spark runtime files, build output, processed datasets,
models, metrics, and predictions. Inside `dataset/`, it permits the documented
inputs and monthly `yellow_tripdata_2026-??.parquet` files. Put generated data under
`data/` and generated ML output under `artifacts/`.

The existing monthly Parquet files are about 56-72 MiB each and remain ordinary
Git files. GitHub warns above 50 MiB and blocks files above 100 MiB; configure
[Git LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
**before committing** any future file above that limit. This scaffold does not
migrate existing data or rewrite Git history.

Local `.vscode` settings are excluded from the next repository snapshot; ignoring
files does not remove copies in earlier commits.

Before making the scaffold commit:

```bash
git add .
git diff --cached --stat
git diff --cached --name-status
git status --short
git commit -m "Scaffold PySpark ETL and ML project"
git push
```

Review the staged list before committing. The dataset is already tracked, so
unchanged input files will remain in the remote repository without appearing as
new files in this commit. No commit or push is performed by the scaffold setup.
