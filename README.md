# Bata Sustainability Intelligence

An end-to-end sustainability data engineering and analytics platform built using data from the Bata Sustainability Data Analyst practical assessment.

## Project objectives

- Build a repeatable data engineering pipeline.
- Consolidate supplier audits from multiple sources.
- Validate supplier identities, audit revisions and assessment scores.
- Analyse corrective action plans (CAPs).
- Calculate supplier sustainability and risk indicators.
- Calculate environmental emissions and workplace safety KPIs.
- Expose validated results through a backend API.
- Deliver an interactive sustainability dashboard.
- Integrate an AI analytics assistant using NVIDIA Nemotron.
- Integrate English and Kiswahili voice interaction using MsingiAI Voices.

## Reporting configuration

- Reporting date: 30 November 2026.
- Supplier audit coverage: 1 December 2025 to 30 November 2026.
- Environmental comparison: January-November 2025 and 2026.
- Dataset: Workbook supplied for the Bata Sustainability Data Analyst practical assessment.

## Current pipeline

1. Extract source worksheets.
2. Standardise and combine audit records.
3. Apply audit revision rules.
4. Validate supplier IDs.
5. Validate audit scores.
6. Build data quality logs.
7. Process corrective action plans.
8. Calculate supplier KPIs and risk.
9. Calculate environmental and safety KPIs.
10. Export processed datasets.
11. Export consolidated KPI summary.

## Technology

- Python
- Pandas
- PyArrow / Parquet
- Pytest
- FastAPI (planned API layer)
- PostgreSQL (planned database)
- Next.js / TypeScript (planned frontend)
- NVIDIA Nemotron (planned AI assistant)
- MsingiAI Voices (planned speech integration)

## Repository structure

- `backend/` - data pipeline, API and services
- `data/raw/` - source workbooks (excluded from Git)
- `data/processed/` - generated pipeline outputs (excluded from Git)
- `docs/` - project documentation
- `frontend/` - dashboard application

## Documentation

The project documentation covers the system architecture, source and processed datasets, KPI calculation methodology, and data quality controls.

| Document | Description |
|---|---|
| [Architecture](docs/architecture.md) | System architecture, pipeline design and planned application components |
| [Data Dictionary](docs/data_dictionary.md) | Source workbook fields and processed dataset definitions |
| [KPI Definitions](docs/kpi_definitions.md) | KPI formulas, reporting periods and current pipeline results |
| [Data Quality and Limitations](docs/data_quality_and_limitations.md) | Validation results, identified exceptions, limitations and recommended improvements |

## Validation

Run the test suite:

    PYTHONPATH=backend python -m pytest backend/tests/ -v

Run the pipeline:

    PYTHONPATH=backend python -m app.pipeline.run_pipeline

## Important data limitation

The supplied workbook's cached B6 answer is USD 25,211,000. Independent recalculation using its own Latest_Audit and Supplier_KPIs data, applying the stated high-risk rule, produces USD 19,946,000.

The USD 5,265,000 difference remains unexplained and is treated as a source-workbook answer inconsistency. The pipeline uses the independently reconciled result rather than forcing the cached answer.

## Data and reporting disclaimer

This is a portfolio project built using the Bata Sustainability Data Analyst practical assessment workbook. The emission factors are supplied assessment values and have not been verified as official Bata emissions reporting factors. The analysis should be understood in the context of the supplied assessment dataset and must not be presented as independently verified corporate sustainability disclosures.
