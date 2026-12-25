# System Architecture

## 1. Project Overview

Bata Sustainability Intelligence is an end-to-end data engineering and analytics platform built using the data supplied in the Bata Sustainability Data Analyst practical assessment workbook.

The platform transforms assessment workbook data into traceable sustainability insights covering supplier audits, corrective actions, environmental performance and workplace safety.

## 2. High-Level Architecture

The system separates data processing, storage, APIs, presentation and AI interaction.


## 3. Current Data Engineering Pipeline

### 3.1 Extraction
The pipeline reads the assessment workbook from `data/raw/bata_sustainability_training.xlsx`. The source workbook is excluded from Git version control.

### 3.2 Standardisation
Python and Pandas standardise audit records from Firm A, Firm B and the late audit batch. Operations include supplier ID normalisation, date and numeric conversion, score scaling and schema alignment.

### 3.3 Deduplication and Validation
The pipeline keeps the highest revision for each Audit_ID. It identifies unknown suppliers and invalid scores, retains relevant records for quality checks, and excludes invalid scores from score-based calculations.

### 3.4 Analytics
The pipeline calculates supplier coverage, latest audit scores, zero-tolerance findings, high-risk supplier spend, CAP metrics, emissions, emissions intensity and workplace safety indicators.

The assessment reporting date is 30 November 2026.

### 3.5 Outputs
Processed datasets are exported in Parquet format to `data/processed/`. The consolidated KPI summary is exported to `data/processed/kpi_summary.json`.


## 4. Planned Application Architecture

### 4.1 PostgreSQL Database
PostgreSQL will provide persistent storage for validated audits, suppliers, corrective actions, environmental records, safety data and calculated KPIs.

### 4.2 FastAPI Backend
FastAPI will expose validated information through endpoints for dashboard KPIs, supplier risk, audit history, corrective actions, environmental performance and workplace safety.

### 4.3 Frontend Dashboard
The dashboard will use Next.js, TypeScript and Tailwind CSS. It will present sustainability indicators, charts, supplier risk information and corrective action status using the approved Bata dashboard layout.

### 4.4 AI Assistant
NVIDIA Nemotron will power the planned natural-language analytics assistant. Numerical answers will be grounded in verified backend analytics and database queries.

### 4.5 Voice Interaction
MsingiAI Voices will provide planned speech-to-text (ASR) and text-to-speech (TTS) capabilities for English and Kiswahili interaction.

Voice requests will use the backend AI and analytics services.

## 5. Technology Stack

| Layer | Technology | Status |
|---|---|---|
| Source data | Excel workbook | Available |
| Data processing | Python, Pandas | Implemented |
| Processed storage | Parquet | Implemented |
| KPI summary | JSON | Implemented |
| Automated tests | Pytest | Implemented |
| Database | PostgreSQL | Planned |
| API | FastAPI | Planned |
| Frontend | Next.js, TypeScript, Tailwind CSS | Planned |
| AI assistant | NVIDIA Nemotron | Planned |
| Speech services | MsingiAI Voices | Planned |
| Frontend hosting | Vercel | Planned |


## 6. Design Principles

1. **Data quality first:** validate and standardise data before analytical use.
2. **Traceability:** preserve intermediate outputs and quality logs for investigation.
3. **Reproducibility:** make pipeline execution repeatable.
4. **Separation of concerns:** keep processing, storage, APIs, presentation and AI services independent.
5. **Grounded AI:** use validated analytics and controlled data access for numerical responses.
6. **Secure configuration:** keep API keys and credentials in backend environment configuration, never in frontend source code or Git.

## 7. Current Implementation Status

The Python data pipeline, Parquet exports, KPI summary and automated tests are implemented.

PostgreSQL persistence, API endpoints, frontend dashboard development, AI integration, voice interaction and deployment remain planned development tasks.
