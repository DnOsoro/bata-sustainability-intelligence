# Data Dictionary

## 1. Purpose

This document describes the source workbook, important source fields, processed datasets and calculated outputs used by Bata Sustainability Intelligence.

The source is the Bata Sustainability Data Analyst practical assessment workbook.

## 2. Source Workbook

File: `data/raw/bata_sustainability_training.xlsx`

### 2.1 Primary source sheets

| Worksheet | Purpose |
|---|---|
| Suppliers | Supplier master records and annual spend |
| Audits_FirmA | Firm A supplier audit records |
| Audits_FirmB | Firm B supplier audit records |
| Late_Batch | Additional audit records |
| CAPs | Corrective Action Plan records |
| Site_Monthly | Monthly site production, energy and safety data |
| Emission_Factors | Electricity and diesel emissions factors |

### 2.2 Supporting assessment sheets

The workbook also contains Instructions, Dashboard, Dashboard_Pivots, Latest_Audit, Profile_Audit, Answers, DQ_Log, Clean_FirmA, Clean_FirmB, Combined_Audits, Deduplicated_Audits, Supplier_Check, Valid_Supplier_Audits, Valid_CAPs, Supplier_KPIs, CAP_Analysis, CAP_KPIs, Clean_Site_Data, Site_Yearly_KPIs, Site_Year_Comparison, Site_KPIs and Clean_Late_Batch.

These sheets support the assessment instructions, profiling, intermediate calculations and reporting.

## 3. Supplier Master Fields

Source: `Suppliers`

| Field | Description |
|---|---|
| Supplier_ID | Unique supplier identifier |
| Supplier_Name | Supplier name |
| Country | Supplier country |
| Tier | Supplier tier classification |
| Category | Supplier business category |
| Annual_Spend_USD | Annual supplier spend in USD |

Supplier identifiers are trimmed and converted to uppercase before matching.

## 4. Audit Fields

### 4.1 Standardised audit schema

The pipeline aligns Firm A, Firm B and Late Batch records into a common schema.

| Field | Description |
|---|---|
| Audit_ID | Unique audit reference |
| Supplier_ID | Supplier linked to the audit |
| Audit_Date | Date of the audit |
| Revision | Audit revision or version |
| Score | Audit score on a 0–100 scale |
| ZT_Findings | Number of zero-tolerance findings |
| Major_Findings | Number of major findings |
| Minor_Findings | Number of minor findings |
| Source_Firm | Origin of the audit record |
| Score_Valid | Boolean indicator of score validity |

### 4.2 Firm B source-field mapping

| Firm B field | Standardised field |
|---|---|
| AuditRef | Audit_ID |
| VendorCode | Supplier_ID |
| VisitDate | Audit_Date |
| Version | Revision |
| Result | Score |
| ZT | ZT_Findings |
| MAJ | Major_Findings |
| MIN | Minor_Findings |

Firm B fractional scores are converted to the 0–100 scale.

### 4.3 Audit validation rules

- Supplier IDs are trimmed and uppercased.
- The highest revision is retained for each Audit_ID.
- Valid scores must be within 0–100.
- Invalid scores remain identifiable in quality outputs but are excluded from score-based calculations.
- Audits linked to unknown suppliers are logged and excluded from supplier and CAP results.

## 5. Corrective Action Plan (CAP) Fields

Source: `CAPs`

| Field | Description |
|---|---|
| CAP_ID | Unique corrective action identifier |
| Audit_ID | Audit associated with the corrective action |
| Severity | Finding severity, such as Major or ZT |
| Due_Date | Required completion date |
| Closed_Date | Actual closure date; blank when still open |
| Root_Cause | Recorded cause of the finding |

### 5.1 Processed CAP fields

The processed dataset `caps_clean.parquet` includes additional calculated fields:

| Field | Description |
|---|---|
| Audit_Match | Indicates whether the CAP links to a supplier-valid audit |
| CAP_Status | Open or Closed status |
| Overdue_Status | Indicates an open CAP past its due date |
| Closed_On_Time | Indicates closure on or before the due date |

CAP calculations use the reporting date of 30 November 2026.

## 6. Environmental and Safety Fields

Source: `Site_Monthly`

| Field | Description |
|---|---|
| Site_ID | Identifier for the reporting site |
| Country | Country where the site operates |
| Month | Reporting month |
| Electricity_Unit | Electricity measurement unit: kWh or MWh |
| Electricity | Reported electricity consumption |
| Diesel_Litres | Diesel consumption in litres |
| Pairs_Produced | Number of pairs produced |
| Hours_Worked | Total hours worked |
| LTI | Lost Time Injuries |
| Near_Misses | Reported near-miss incidents |

### 6.1 Processed environmental fields

The processed dataset `site_environmental.parquet` contains:

| Field | Description |
|---|---|
| Electricity_MWh | Electricity converted to megawatt-hours |
| Electricity_kWh | Electricity converted to kilowatt-hours |
| Electricity_Emission_Factor | Country-specific kgCO2e per kWh |
| Electricity_Emissions_kgCO2e | Electricity-related emissions |
| Diesel_Emissions_kgCO2e | Diesel-related emissions |
| Total_Emissions_kgCO2e | Combined electricity and diesel emissions |
| Total_Emissions_tCO2e | Total emissions converted to tonnes |
| Emissions_Intensity_kgCO2e_per_Pair | Emissions per pair produced |

### 6.2 Emission factors

The assessment workbook supplies these factors:

| Country or source | Factor |
|---|---:|
| Kenya electricity | 0.12 kgCO2e/kWh |
| India electricity | 0.71 kgCO2e/kWh |
| Bangladesh electricity | 0.62 kgCO2e/kWh |
| Vietnam electricity | 0.66 kgCO2e/kWh |
| Diesel | 2.68 kgCO2e/litre |

These are supplied assessment values and are not independently verified corporate reporting factors.

## 7. Processed Parquet Datasets

All processed datasets are exported to `data/processed/`.

| Dataset | Rows | Purpose |
|---|---:|---|
| audits_combined.parquet | 112 | Combined Firm A, Firm B and Late Batch audit records |
| audits_deduplicated.parquet | 104 | Audit records after keeping the highest revision |
| audits_clean.parquet | 100 | Deduplicated audits linked to known suppliers |
| audits_valid_scores.parquet | 98 | Supplier-valid audits with valid scores |
| audits_invalid_scores.parquet | 2 | Supplier-valid audits with invalid scores |
| unknown_suppliers.parquet | 4 | Audit records referencing unknown suppliers |
| audit_quality_log.parquet | 3 | Recorded data quality issues and treatments |
| caps_clean.parquet | 165 | CAP records linked to supplier-valid audits |
| latest_supplier_audits.parquet | 45 | Latest audit record for each represented supplier |
| high_risk_suppliers.parquet | 9 | Suppliers meeting the high-risk definition |
| site_environmental.parquet | 110 | Standardised monthly site environmental and safety data |

### 7.1 Audit dataset fields

The combined, deduplicated, clean, valid-score, invalid-score, unknown-supplier and latest-audit datasets share this standardised audit schema:

`Audit_ID`, `Supplier_ID`, `Audit_Date`, `Revision`, `Score`, `ZT_Findings`, `Major_Findings`, `Minor_Findings`, `Source_Firm`, `Score_Valid`.

### 7.2 Quality log fields

The `audit_quality_log.parquet` dataset contains:

| Field | Description |
|---|---|
| Issue_Type | Type of data quality issue |
| Rows_Affected | Number of affected records |
| Treatment | Action applied by the pipeline |
| Source_Owner | Source or owner associated with the issue |

### 7.3 High-risk supplier fields

The `high_risk_suppliers.parquet` dataset contains supplier identifiers, names, countries, tiers, categories, annual spend and calculated `Risk_Status`.

### 7.4 Dataset formats and data types

Parquet is used for processed analytical datasets. The exported datasets use typed fields, including strings, integers, floating-point numbers, booleans and dates.

The pipeline also exports `kpi_summary.json`, which contains the reporting date, audit quality metrics, supplier KPIs, CAP KPIs, environmental and safety KPIs, and emission factors.

## 8. KPI Summary Output

File: `data/processed/kpi_summary.json`

Top-level sections:

- `Reporting_Date`
- `Audit_Quality`
- `Supplier_KPIs`
- `CAP_KPIs`
- `Environmental_and_Safety_KPIs`
- `Emission_Factors`

The reporting date is 30 November 2026. Environmental comparisons cover January to November 2025 and January to November 2026.
