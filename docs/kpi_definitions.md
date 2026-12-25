# KPI Definitions

## 1. Purpose

This document defines the business metrics calculated by the Bata Sustainability Intelligence pipeline.

All calculations follow the supplied Bata Sustainability Data Analyst practical assessment instructions.

## 2. Reporting Configuration

| Setting | Definition |
|---|---|
| Reporting date | 30 November 2026 |
| Supplier audit coverage period | 1 December 2025 – 30 November 2026 |
| Environmental comparison | January–November 2025 versus January–November 2026 |
| Audit score scale | 0–100 |
| Electricity reporting unit | MWh |
| Emissions reporting unit | tCO2e |
| Emissions intensity | kgCO2e per pair produced |

## 3. Audit Quality KPIs

| KPI | Definition |
|---|---|
| Original Audit Rows | Total records from Firm A, Firm B and Late Batch before deduplication |
| Superseded Rows Removed | Number of records removed when retaining the highest revision per Audit_ID |
| After Deduplication | Audit records remaining after revision selection |
| Unknown Supplier Rows | Deduplicated audit records whose Supplier_ID is absent from the Suppliers master |
| Supplier-Valid Audit Rows | Deduplicated audit records linked to known suppliers |
| Valid Score Rows | Supplier-valid audit records with scores between 0 and 100 |
| Invalid Score Rows | Supplier-valid audit records with scores outside the permitted range or otherwise invalid |

Invalid-score records are retained for audit traceability and coverage but excluded from score-based averages.

## 4. Supplier KPIs

### 4.1 Supplier Audit Coverage

**Formula:**

`(Number of master suppliers with at least one valid audit in the reporting period / Total suppliers in the master) × 100`

A supplier is covered when at least one supplier-valid audit is dated between 1 December 2025 and 30 November 2026.

### 4.2 Average Latest Audit Score

**Formula:**

`Sum of valid latest audit scores / Number of suppliers with valid latest audit scores`

Only the latest audit for each supplier is considered. Suppliers whose latest audit score is invalid are excluded from this average.

### 4.3 Suppliers with Latest Zero-Tolerance Findings

Count of suppliers whose latest audit has one or more zero-tolerance findings.

**Condition:** `ZT_Findings >= 1`

### 4.4 High-Risk Suppliers

A supplier is classified as high risk when either condition is true:

- Latest valid audit score is below 60.
- Latest audit has one or more zero-tolerance findings.

**Condition:** `Latest valid score < 60 OR Latest ZT_Findings >= 1`

### 4.5 Annual Spend with High-Risk Suppliers

**Formula:**

`Sum of Annual_Spend_USD for all high-risk suppliers`

Spend is taken from the supplier master and counted once per high-risk supplier.

## 5. Corrective Action Plan (CAP) KPIs

All CAP calculations use supplier-valid audit records and the reporting date of 30 November 2026.

### 5.1 Total CAPs

Count of CAP records linked to supplier-valid audits.

### 5.2 Closed CAPs

Count of CAPs with a recorded Closed_Date.

### 5.3 Open CAPs

Count of CAPs without a Closed_Date.

**Condition:** `Closed_Date is null`

### 5.4 Overdue Open CAPs

Count of CAPs that remain open and have a Due_Date before 30 November 2026.

**Condition:** `Closed_Date is null AND Due_Date < 2026-11-30`

### 5.5 Open CAPs Not Yet Overdue

Count of open CAPs whose Due_Date is on or after 30 November 2026.

### 5.6 Overall CAP Closure Rate

**Formula:**

`(Closed CAPs / Total CAPs) × 100`

For this assessment, the overall closure rate is 61.82%.

### 5.7 On-Time CAP Closure Rate

**Formula:**

`(CAPs closed on or before their Due_Date / Total closed CAPs) × 100`

Only closed CAPs are included in the denominator. A CAP closed after its due date is classified as a late closure.

The assessment on-time closure rate is 74.51%.

### 5.8 CAP KPI Interpretation

Overall closure rate measures how much of the CAP workload has been completed.

On-time closure rate measures how reliably completed CAPs met their deadlines. These are different measures and must not be presented as interchangeable.

## 6. Environmental and Safety KPIs

Environmental comparisons cover January to November 2025 and January to November 2026. Electricity and emissions are calculated using the factors supplied in the assessment workbook.

### 6.1 Electricity Consumption

Total electricity consumed across all sites during January to November 2026.

All source readings are converted to MWh using the recorded Electricity_Unit.

### 6.2 Electricity Emissions

**Formula:**

`Electricity consumption (kWh) × Country electricity emission factor`

The result is expressed in kgCO2e.

### 6.3 Diesel Emissions

**Formula:**

`Diesel consumption (litres) × Diesel emission factor`

The assessment workbook supplies a diesel factor of 2.68 kgCO2e per litre.

### 6.4 Total Emissions

**Formula:**

`(Electricity emissions kgCO2e + Diesel emissions kgCO2e) / 1,000`

The result is expressed in tonnes of CO2 equivalent (tCO2e).

### 6.5 Emissions Intensity

**Formula:**

`Total emissions (kgCO2e) / Total pairs produced`

The result is expressed as kgCO2e per pair.

### 6.6 Emissions Intensity Percentage Change

**Formula:**

`((2026 intensity - 2025 intensity) / 2025 intensity) × 100`

A negative percentage indicates an improvement in emissions intensity. A positive percentage indicates an increase.

### 6.7 Lost Time Injury Frequency Rate (LTIFR)

**Formula:**

`(Lost Time Injuries × 1,000,000) / Hours Worked`

The reporting period is January to November 2026.

### 6.8 Near Misses

Total recorded near-miss incidents across all sites during the reporting period.

## 7. Current Pipeline Results

The following results were generated from the supplied assessment workbook using the implemented pipeline.

### 7.1 Audit Quality

| Metric | Result |
|---|---:|
| Combined audit records | 112 |
| Superseded revisions removed | 8 |
| Records after deduplication | 104 |
| Unknown supplier records | 4 |
| Supplier-valid audit records | 100 |
| Valid audit scores | 98 |
| Invalid audit scores | 2 |

Invalid-score audit records are retained for audit traceability but excluded from score-based calculations.

### 7.2 Supplier Performance and Risk

| Metric | Result |
|---|---:|
| Suppliers in master | 48 |
| Suppliers with valid audit coverage | 38 |
| Audit coverage | 79.17% |
| Average latest valid audit score | 75.69 |
| Suppliers with latest ZT findings | 6 |
| High-risk suppliers | 9 |
| Annual spend with high-risk suppliers | USD 19,946,000 |

### 7.3 Corrective Action Plans

| Metric | Result |
|---|---:|
| Total CAPs | 165 |
| Closed CAPs | 102 |
| Open CAPs | 63 |
| Overdue open CAPs | 31 |
| Open CAPs not yet overdue | 32 |
| Closed on time | 76 |
| Closed late | 26 |
| Overall closure rate | 61.82% |
| On-time closure rate | 74.51% |

### 7.4 Environmental and Safety Performance

| Metric | Jan-Nov 2025 | Jan-Nov 2026 |
|---|---:|---:|
| Electricity consumption (MWh) | 18,775.26 | 16,815.73 |
| Diesel consumption (litres) | 479,890 | 526,531 |
| Total emissions (tCO2e) | 10,354.35 | 9,640.06 |
| Production (pairs) | 10,299,151 | 9,831,904 |
| Emissions intensity (kgCO2e/pair) | 1.0054 | 0.9805 |
| Lost Time Injuries | 20 | 18 |
| Hours worked | 5,793,745 | 5,741,086 |
| Near misses | 526 | 528 |

The January-November 2026 emissions intensity decreased by 2.47% compared with the same period in 2025.

The 2026 Lost Time Injury Frequency Rate is 3.135.


## 8. Calculation Notes and Data Limitations

### 8.1 High-Risk Supplier Spend Reconciliation

The workbook cached answer for annual spend with high-risk suppliers is USD 25,211,000.

The pipeline independently identifies nine high-risk suppliers using the stated assessment rule and calculates their combined annual spend as USD 19,946,000.

The difference is USD 5,265,000. The pipeline result is retained because it is supported by the latest-audit records, supplier master and stated high-risk conditions. The cached workbook answer is not used to override the recalculation.

### 8.2 Reporting Period

The available environmental records cover January to November. December data is not available in the supplied workbook.

Environmental comparisons therefore use January-November 2025 and January-November 2026, rather than full calendar years.

### 8.3 Emission Factors

The electricity and diesel emission factors are taken from the supplied assessment workbook. They have not been independently verified as official Bata corporate reporting factors.

### 8.4 Supplier and Audit Data Quality

Four audit records reference supplier IDs that do not match the supplier master. These records are logged and excluded from supplier and CAP results.

Two audit records have invalid scores. They are retained for traceability but excluded from score-based calculations.

### 8.5 CAP Data Completeness

Nine CAP records have missing Root_Cause values. These missing values are retained as data-quality observations rather than replaced with assumptions.

Blank Closed_Date values are used to identify open CAPs under the assessment rules.

### 8.6 Appropriate Use of Results

This project analyses the supplied Bata Sustainability Data Analyst practical assessment workbook. Its calculated results and assessment-supplied emission factors should not be presented as independently verified corporate sustainability disclosures.
