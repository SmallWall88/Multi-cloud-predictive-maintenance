# Reproduction

## Offline

From the repository root:

1. Run `python scripts/reconcile.py`. The evidence contains two quality files (3 rows each), two compressor files (212 rows each) and two summary files. It compares by tier/date, normalizes numeric types using Decimal, checks duplicate keys, counts and flagged dates. It doesn't access either cloud.
2. Optional: create a virtual environment and install `requirements.txt`. On Windows PowerShell:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe scripts\make_figures.py
   ```

3. Obtain the original AI4I CSV from [UCI](https://archive.ics.uci.edu/dataset/601/ai4i) and the original MetroPT-3 CSV from [UCI](https://archive.ics.uci.edu/dataset/791/metropt+3+dataset), or extract the private original AWS backup. Preserve their CSV headers. Put them in a local folder (e.g. `data/bronze/`). The script accepts `metropt3.csv` or `MetroPT3(AirCompressor).csv`.
4. Run `python scripts/analyze_raw.py --bronze data/bronze`. It writes local results to `local-output/`. The original capstone method uses half-open hourly bins, 180-reading minimum per hour, preceding 1-7 day reference windows excluding flagged dates, and matched eligible hours. No forecasting or train/test model is claimed.

## AWS cloud (optional; runs may incur costs)

- Use an isolated sandbox with S3 Block Public Access, appropriate encryption and restricted IAM. Create your own bucket and Glue database, with distinct empty Silver/Gold prefixes. Do not use the original account.
- Upload the raw CSV files to `bronze/ai4i2020.csv` and `bronze/metropt3.csv`.
- Create two Glue Spark script jobs using the scripts in `aws/glue/`, with an authorized IAM role and job arguments `--DATA_BUCKET` (bucket name only) and `--CATALOG_DATABASE` (your database name). Saved settings: Glue 6.0, G.1X, 2 workers, 10-minute timeout; adjust to runtime availability and budget. Scripts are an adapted export and have been syntax checked, not rerun in Glue.
- Run each job once into an empty destination; verify the generated catalog table schemas and monthly partitions against the sanitized JSON. Do not rerun into an existing location without planning deduplication/replacement; the original writer can create additional files.
- Select the same catalog database in Athena, replace YOUR_BUCKET in the CTAS SQL, and run each statement individually. Ensure empty Gold output paths and a private query-results location. Do not reuse CTAS destinations with existing objects.
- Run validation and partition tests after Gold exists. Compare count and grouped results with the bundled evidence. Record scan bytes and runtime separately; billing minimums and caching may matter.
- Remove only resources created for the reproduction when finished.

## Azure Data Explorer (optional)

- Select an empty target ADX database. Run each command in `azure/kql/schema.kql` separately. The original retention policy was omitted; use reviewed destination defaults.
- Ingest AI4I into the Bronze table using the recovered CSV mapping, skipping the header. MetroPT Bronze was represented as raw lines in a single string column; retain whole lines and verify the timestamp field. A CSV-as-columns ingestion into a single string column is not equivalent.
- The exact original Azure transformation commands were not exported. The read-only queries in `azure/kql/reconstructed-transformations.kql` reconstruct the documented type conversions and aggregations; inspect their results before choosing an ingestion/materialization approach. Do not overwrite existing tables.
- Once Silver and Gold are populated, run blocks in `azure/kql/analysis.kql`. Compare results to the CSVs included here.
- The former Synapse resource group was deleted as course cleanup. Separate original Synapse scripts are not included.

## Evidence provenance

AWS Gold CSVs were downloaded from Athena results tied to the December 3 executions. AWS reconciliation totals are from December 13 query results. Azure CSVs and schema were exported December 21. Dates and numeric formatting in the exported CSVs were normalized; no numeric values were altered. Query history preserves all 16 records with bucket placeholders and execution identifiers omitted. Athena SQL is grouped by purpose (duplicate statements removed). Job and catalog JSON are selected metadata, not deployable infrastructure templates. The full private archive with raw data and unredacted cloud metadata remains separate.

The chart script and raw analysis were run during packaging. The original cloud jobs were not rerun. Validate license permissions and review all files before public publishing.
