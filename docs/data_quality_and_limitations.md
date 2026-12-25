# Data Quality and Limitations

## 1. Purpose

This document records the data quality checks, identified exceptions, treatment decisions and limitations of the Bata Sustainability Intelligence pipeline.

It explains how the pipeline handles incomplete, inconsistent and invalid records and identifies considerations for interpreting its outputs.

## 2. Data Source and Scope

The project uses the supplied Bata Sustainability Data Analyst practical assessment workbook.

The workbook contains supplier, audit, corrective action, environmental, production and safety information.

The reporting date for supplier and CAP assessment calculations is 30 November 2026.

Environmental and safety comparisons cover January to November 2025 and January to November 2026.

The assessment workbook is the source for this project. Its contents and emission factors have not been independently verified as official corporate sustainability disclosures.

## 3. Data Quality Controls

The pipeline implements the following controls:

- Supplier IDs are trimmed and converted to uppercase before matching.
- Audit records from both audit firms and the late batch are standardised into a common structure.
- The highest revision or version is retained for each Audit_ID.
- Firm B fractional scores are converted to the 0–100 scale.
- Audit scores outside the valid 0–100 range are flagged.
- Supplier IDs are checked against the supplier master.
- CAP records are matched to supplier-valid audit records.
- Environmental units are standardised before consumption and emissions calculations.
- Required emission factors are checked before environmental calculations.
- Data quality exceptions are exported for inspection.

## 4. Identified Data Quality Results


### 4.1 Audit Processing

| Check | Result | Treatment |
|---|---:|---|
| Combined audit records | 112 | Includes both audit firms and the late batch |
| Superseded revisions | 8 | Removed during deduplication |
| Records after deduplication | 104 | Retained for supplier validation |
| Unknown supplier records | 4 | Logged and excluded from supplier results |
| Supplier-valid audit records | 100 | Retained for downstream processing |
| Valid audit scores | 98 | Eligible for score-based calculations |
| Invalid audit scores | 2 | Retained for traceability, excluded from score-based calculations |

### 4.2 Supplier Coverage

The supplier master contains 48 suppliers.

A total of 38 suppliers have valid audit coverage within the assessment reporting period, giving coverage of 79.17%.

The remaining 10 suppliers have no qualifying valid audit coverage in the reporting period.

### 4.3 Corrective Action Plans

| Check | Result |
|---|---:|
| Raw CAP records | 171 |
| CAP records linked to supplier-valid audits | 165 |
| Unmatched CAP records | 6 |
| CAP records with missing Root_Cause | 9 |

The six unmatched CAP records relate to audits associated with unknown supplier IDs. They are excluded from supplier-valid CAP calculations.

### 4.4 Environmental and Safety Data

The environmental dataset contains 110 site records.

The pipeline standardises electricity units and validates the country and diesel emission factors before calculating emissions.

The supplied assessment factors are:

| Factor | Value |
|---|---:|
| Kenya electricity | 0.12 kgCO2e/kWh |
| India electricity | 0.71 kgCO2e/kWh |
| Bangladesh electricity | 0.62 kgCO2e/kWh |
| Vietnam electricity | 0.66 kgCO2e/kWh |
| Diesel | 2.68 kgCO2e/litre |

These are assessment-supplied values, not independently verified corporate emission factors.

## 5. Known Limitations and Their Impact

### 5.1 High-Risk Supplier Spend Discrepancy

The workbook cached answer for annual spend with high-risk suppliers is USD 25,211,000.

The pipeline calculates USD 19,946,000 using the stated high-risk rule, latest supplier audit records and supplier master.

The difference is USD 5,265,000. The pipeline retains its independently recalculated result rather than forcing the output to match the cached workbook answer.

This discrepancy should be reviewed before the figure is used in any formal reporting.

### 5.2 Missing December Environmental Records

The available site records cover January to November only.

Consequently, the environmental comparison is based on eleven months in each year. It should not be described as a full-year 2025 or 2026 comparison.

### 5.3 Emission Factor Verification

The emission factors are taken directly from the assessment workbook. Their methodology, source year and suitability for official corporate reporting have not been independently verified.

### 5.4 Missing CAP Root Causes

Nine CAP records have no recorded Root_Cause value.

The pipeline preserves these missing values rather than inventing explanations. This limits root-cause analysis for those records.

### 5.5 Supplier Coverage Gaps

Ten suppliers in the master do not have qualifying valid audit coverage within the reporting period.

Their absence from the coverage population does not establish that they have no sustainability risks. Additional audit information may be required.

### 5.6 Assessment Data Scope

The results describe the supplied practical assessment workbook and the calculations implemented in this portfolio project. They should not be interpreted as independently audited or verified Bata corporate sustainability disclosures.

## 6. Recommended Data Improvements

1. Investigate the high-risk supplier spend discrepancy and reconcile the cached workbook answer with the underlying supplier and audit records.
2. Obtain the missing December site records before preparing full-year environmental comparisons.
3. Confirm emission factor sources, reporting boundaries and applicable factor versions before external sustainability reporting.
4. Complete missing CAP root-cause information and improve closure documentation.
5. Investigate suppliers without qualifying audit coverage and plan appropriate follow-up audits.
6. Resolve unknown supplier IDs and invalid audit scores at source where possible.

## 7. Pipeline Treatment Principle

The pipeline prioritises traceability and transparent exception handling.

Invalid or unmatched records are not silently converted into valid records. Where assessment rules require exclusion, the affected records are logged and excluded from the relevant calculations while preserving available information for review.
