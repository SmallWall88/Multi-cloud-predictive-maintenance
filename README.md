# Multi-Cloud Industrial Predictive Maintenance
**Bernardo Murillo · Mesa Community College · CLD 417 Cloud Data Engineering · Fall 2026**

A multi-cloud batch analytics project exploring industrial equipment failure patterns, demonstrating typed ingestion, medallion layers, partitioned Parquet, SQL analytics and cross-platform reconciliation.

## Results

| Measure | Result |
|---|---:|
| AI4I synthetic machining observations | 10,000 |
| Recorded machine failures | 339 (3.39%) |
| MetroPT-3 compressor readings | 1,516,948 |
| Observed daily summaries | 212 |
| Original Athena executions recovered | 16 successful |
| AWS / Azure exported quality rows matched | 3 / 3 |
| AWS / Azure exported daily rows matched | 212 / 212 |
| Partition-filtered bytes scanned | 465.02 KB vs 3.32 MB (~86% less) |

The December 2026 recovery analysis compared every numeric value in each of the 215 exported Gold rows after normalizing CSV formatting. All matched exactly at the precision of the exports. Four count-based reconciliation fields also matched. This is **output reconciliation, not byte-for-byte comparison of raw cloud databases**.

## Architecture

```mermaid
flowchart LR
  A[UCI CSV datasets] --> B[AWS S3 Bronze]
  A --> C[Azure ADX Bronze]
  B --> D[Glue PySpark Silver]
  D --> E[Snappy Parquet / Glue Catalog]
  E --> F[Athena CTAS Gold]
  C --> G[ADX typed Silver]
  G --> H[ADX Gold]
  F --> I[CSV output reconciliation]
  H --> I
```

Azure Synapse serverless SQL was also explored during the course; its resource group was deleted as part of lab cleanup. The retained ADX cluster, schema and outputs are the Azure evidence shipped here.

## Findings

![Failure rates: L 3.92%, M 2.77%, H 2.09%](docs/failure-rates.png)

Tier L had the highest observed failure rate, including within each tool-wear band. The highest wear band (200+ min) had the highest observed rate in each tier. This supports investigation of tool wear and torque, not a causal conclusion.

![Daily oil temperature and motor current, with reported leak dates marked](docs/compressor-signals.png)

Seven calendar days intersect four documented leak windows. During those windows, oil temperature and motor current were higher than in the preceding 24 hours in the capstone analysis. Only the July event showed clearly higher paired pre-event averages on both signals relative to prior-day reference windows; it had just one qualifying reference day. Daily aggregates can hide short spikes and should not be used alone for maintenance alarms.

**Recommendation:** pilot a maintenance-record integration, validate sensor signals by asset and operating condition, and have technicians review possible alerts. The data do not establish a dependable lead time or operational threshold.

## Repository contents

| Path | Purpose |
|---|---|
| `aws/glue/` | Exported visual-job PySpark logic, parameterized for a new bucket and catalog; selected saved configuration |
| `aws/catalog/` | Sanitized table and partition definitions |
| `aws/athena/` | Recovered CTAS, validation and partition-test SQL; capstone wear-band query |
| `azure/kql/` | Recovered database schema and analysis queries; reconstructed read-only transformation examples |
| `evidence/` | Normalized original AWS and Azure Gold CSVs, query history, reconciliation output, reproduced capstone summaries |
| `scripts/` | Offline validation, raw-data analysis and chart generation |
| `docs/` | Reproduction notes and charts |

## Run the evidence check locally

Python 3.10+ is sufficient. No cloud subscription or third-party dependencies required for this check.

```bash
python scripts/reconcile.py
```

For the optional full raw-data analysis and chart regeneration, see [reproduction instructions](docs/reproduce.md). Raw UCI files and full backup artifacts are not included.

## Limitations

- AI4I is a synthetic machining dataset. MetroPT-3 covers a single compressor and four reported events.
- Daily aggregates, incomplete hourly coverage, operating mode changes and scarce reference windows limit inference.
- The 86% decrease is in scanned data for two recorded Athena runs. Both hit the same billing minimum in the lab; the result does not establish a production cost advantage.
- Cloud transformations were not rerun after parameterization. The captured outputs, schema and metadata are from the original lab. Offline output comparison and raw capstone computations were rerun during portfolio packaging.
- The default Glue rule (ColumnCount > 0) is only a basic check. Stronger checks for nulls, timestamps, binary labels and reconciliation are recommended before production.

## Data attribution

- Stefan Matzka, AI4I 2020 Predictive Maintenance Dataset (2020), UCI Machine Learning Repository, [DOI 10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C).
- Narjes Davari, Bruno Veloso, Rita Ribeiro and João Gama, MetroPT-3 Dataset (2021), UCI Machine Learning Repository, [DOI 10.24432/C5VW3R](https://doi.org/10.24432/C5VW3R).

Both source datasets are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Included aggregate CSVs and plots are derived from those datasets and retain attribution. The repository code has no selected open-source license yet; the owner should review course and generated-code permissions before choosing one.

## Provenance and AI assistance

Course implementation and source cloud artifacts are from Bernardo Murillo's Fall 2026 coursework. AWS Glue generated the visual-job scaffolding. ChatGPT assisted with analysis, troubleshooting, report formatting, packaging, parameterization and the new offline validation/visualization scripts. The capstone's Appendix B analysis was adapted for a command-line input and rerun on the recovered AWS Bronze datasets. This repository distinguishes exported results from reconstructed examples and does not claim a live production deployment.
