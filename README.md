# Bata Sustainability Intelligence

### An AI-powered sustainability analytics, data engineering and reporting platform.

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js-black?logo=next.js)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Strict-blue?logo=typescript)](https://www.typescriptlang.org/)
[![NVIDIA](https://img.shields.io/badge/AI-NVIDIA%20Nemotron-76B900?logo=nvidia)](https://build.nvidia.com/)
[![Deployment](https://img.shields.io/badge/Deployment-Vercel-black?logo=vercel)](https://vercel.com/)

**Bata Sustainability Intelligence** is an end-to-end analytics platform developed to demonstrate how sustainability data can be transformed into reliable business intelligence through data engineering, interactive visualisation and artificial intelligence.

The platform consolidates environmental performance, supplier sustainability, audit findings, corrective action plans and occupational safety indicators into an interactive reporting environment.

It also introduces a natural-language AI assistant and voice-enabled interaction, making sustainability intelligence accessible to both technical and non-technical users.

**Live application:** [Explore the dashboard](https://bata-sustainability-intelligence.vercel.app/)

**Repository:** [GitHub](https://github.com/DnOsoro/bata-sustainability-intelligence)

---

## Table of contents

- [Project overview](#project-overview)
- [The business problem](#the-business-problem)
- [Solution architecture](#solution-architecture)
- [Core capabilities](#core-capabilities)
- [Technology stack](#technology-stack)
- [Data engineering and processing](#data-engineering-and-processing)
- [AI and voice capabilities](#ai-and-voice-capabilities)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [Environment configuration](#environment-configuration)
- [API and application interfaces](#api-and-application-interfaces)
- [Deployment](#deployment)
- [Data governance and security](#data-governance-and-security)
- [Current scope and future improvements](#current-scope-and-future-improvements)
- [Author](#author)

---

## Project overview

Sustainability reporting involves analysing information from multiple operational areas, identifying performance gaps and communicating findings to decision-makers.

This project demonstrates how those activities can be brought together through a centralised intelligence platform.

The solution provides capabilities for:

- Environmental and carbon emissions monitoring.
- Supplier sustainability and risk assessment.
- Audit performance and corrective action tracking.
- Occupational health and safety reporting.
- Interactive business intelligence dashboards.
- Natural-language data exploration.
- AI-assisted analytical reporting.
- Voice-based interaction through speech recognition and speech synthesis.

The objective is to reduce the distance between raw operational data and actionable management decisions.

## The business problem

Traditional sustainability reporting processes can involve several challenges:

| Challenge | Platform approach |
|---|---|
| Data distributed across multiple files and reporting areas | Centralised data processing and analytical datasets |
| Manual spreadsheet analysis | Automated data transformation and KPI calculations |
| Slow reporting cycles | Interactive dashboards and on-demand analysis |
| Limited access for non-technical employees | Natural-language AI interaction |
| Dependence on IT teams for routine reporting | Self-service analytics and report generation |
| Difficulty identifying sustainability risks | Supplier risk and corrective action intelligence |
| Accessibility limitations | Voice-enabled interaction |

The platform is designed to make sustainability information easier to access, interpret and use.

---

## Solution architecture

The application follows a modular architecture separating data processing, backend services, AI capabilities and frontend presentation.

```mermaid
flowchart TD
    A["Assessment Data Sources"] --> B["Data Engineering Pipeline"]
    B --> C["Validation and Standardisation"]
    C --> D["Processed Analytical Datasets"]
    D --> E["FastAPI Backend"]

    E --> F["Sustainability Analytics APIs"]
    E --> G["AI Assistant Service"]
    E --> H["Voice Services"]

    G --> I["NVIDIA Nemotron"]
    H --> J["MsingiAI Voices"]

    F --> K["Next.js Frontend"]
    G --> K
    H --> K

    K --> L["Interactive Dashboards"]
    K --> M["AI-powered Insights"]
    K --> N["Voice Interaction"]
    K --> O["Reporting and Visualisations"]
```

### Architectural responsibilities

**Data engineering layer**

- Ingests and processes assessment datasets.
- Standardises supplier, audit and sustainability records.
- Validates data quality.
- Applies business rules and reporting definitions.
- Produces analytical datasets for downstream consumption.

**Backend layer**

- Exposes application functionality through FastAPI.
- Serves analytical information to the frontend.
- Coordinates AI assistant requests.
- Handles voice-related integration.
- Provides a separation between business logic and presentation.

**AI layer**

- Uses NVIDIA Nemotron for natural-language analysis.
- Provides a conversational interface to sustainability information.
- Supports analytical explanations and management-oriented insights.

**Frontend layer**

- Provides interactive dashboards and KPI summaries.
- Renders charts and analytical visualisations.
- Supports conversational interaction.
- Presents information in an accessible interface.

---

## Core capabilities

### 1. Environmental performance intelligence

Provides visibility into environmental performance across production sites and countries.

Key indicators include:

- Total greenhouse gas emissions.
- Electricity consumption.
- Diesel consumption.
- Electricity-related emissions.
- Diesel-related emissions.
- Emissions intensity per pair produced.
- Production output.
- Country and site-level comparisons.
- Historical performance trends.

Emissions intensity is calculated as:

\[
\text{Emissions Intensity} =
\frac{\text{Total Emissions (kgCO₂e)}}{\text{Pairs Produced}}
\]

This allows management to assess environmental performance relative to production activity rather than looking at total emissions alone.

### 2. Supplier sustainability intelligence

Provides an overview of supplier audit performance and sustainability risks.

Capabilities include:

- Supplier audit coverage.
- Latest valid audit score analysis.
- Supplier risk classification.
- Zero-tolerance finding identification.
- Supplier country and category analysis.
- High-risk supplier identification.
- Supplier-level corrective action tracking.

The assessment's high-risk classification considers two conditions:

1. The latest valid audit score is below 60.
2. The latest audit contains at least one zero-tolerance finding.

A supplier meeting either condition is classified as high risk.

### 3. Corrective Action Plan management

Provides visibility into audit findings and remediation progress.

Key indicators include:

- Total corrective action plans.
- Open and closed CAPs.
- Overdue corrective actions.
- Closure rates.
- On-time closure performance.
- Severity distribution.
- Root-cause analysis.
- Supplier-level outstanding actions.

This helps identify where corrective action efforts are progressing and where management intervention may be required.

### 4. Occupational health and safety

Supports monitoring of workplace safety indicators.

Metrics include:

- Lost-time injuries.
- Hours worked.
- Near misses.
- Lost Time Injury Frequency Rate.

\[
\text{LTIFR} =
\frac{\text{Lost Time Injuries}}{\text{Hours Worked}}
\times 1,000,000
\]

The platform enables comparisons across production sites and countries.

### 5. Interactive business intelligence

The dashboard provides interactive data exploration through visual analytics.

Supported visualisation types include:

- Bar charts.
- Horizontal bar charts.
- Line charts.
- Area charts.
- Doughnut charts.

The interface is designed to present business metrics in a format that supports quick interpretation and management reporting.

### 6. AI-powered sustainability assistant

The platform integrates NVIDIA Nemotron to enable users to interact with sustainability information using natural language.

Example questions include:

- Which country contributes the most to total emissions?
- Which suppliers require immediate attention?
- How many corrective actions are overdue?
- How has emissions intensity changed between reporting years?
- What sustainability risks should management prioritise?

The objective is to make data exploration more intuitive and reduce the need for users to manually navigate multiple reports.

### 7. Voice-enabled interaction

MsingiAI Voices is integrated to introduce speech-to-text and text-to-speech capabilities.

This supports:

- Voice-based questions.
- Speech-to-text input.
- Text-to-speech responses.
- More accessible interaction with the AI assistant.

The integration provides an additional interaction channel beyond conventional text-based interfaces.

---

## Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| Data processing | Python | Data transformation and validation |
| Data manipulation | Pandas | Analytical processing |
| Analytical storage | Parquet, JSON | Processed datasets and KPI summaries |
| Backend | FastAPI | API and business logic |
| Frontend | Next.js | Application interface |
| Programming language | TypeScript | Frontend application logic |
| Styling | Tailwind CSS | Responsive interface |
| Visualisation | Recharts | Interactive charts |
| Generative AI | NVIDIA Nemotron | Natural-language analysis |
| Speech technology | MsingiAI Voices | ASR and TTS |
| Deployment | Vercel | Application hosting |

---

## Data engineering and processing

The data engineering component is responsible for preparing reliable analytical datasets before they are consumed by the application.

The processing workflow includes:

1. Data ingestion from the supplied assessment files.
2. Data cleaning and standardisation.
3. Supplier identifier normalisation.
4. Audit revision deduplication.
5. Audit score validation.
6. Supplier and audit record matching.
7. Corrective action standardisation.
8. Environmental emissions calculations.
9. KPI aggregation and reporting.
10. Persistence of processed analytical datasets.

### Data quality considerations

The pipeline incorporates business rules to address common reporting challenges, including:

- Inconsistent supplier identifiers.
- Duplicate audit revisions.
- Invalid audit scores.
- Unknown supplier references.
- Missing dates and incomplete records.
- Corrective actions without valid supplier audit relationships.

Invalid audit scores are excluded from valid-score calculations without automatically removing the associated audit record from all other reporting processes.

This distinction helps preserve audit and supplier coverage information while maintaining the integrity of score-based analysis.

---

## Repository structure

```text
bata-sustainability-intelligence/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── assistant.py
│   │   │   └── operations.py
│   │   │
│   │   ├── pipeline/
│   │   │   ├── transform.py
│   │   │   └── supplier_kpis.py
│   │   │
│   │   ├── services/
│   │   │   ├── ai_assistant.py
│   │   │   └── chart_generator.py
│   │   │
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── data/
│   │   └── processed/
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   └── lib/
│   │
│   └── package.json
│
├── data/
│   ├── raw/
│   └── processed/
│
├── tests/
│
├── vercel.json
├── .gitignore
└── README.md
```

*The structure above illustrates the main application components; individual filenames and directories should be checked against the current repository.*

---

## Getting started

### Prerequisites

Ensure the following tools are installed:

- Python 3.12 or compatible version.
- Node.js and npm.
- Git.
- A compatible NVIDIA API account and API key for Nemotron.
- MsingiAI Voices API credentials for voice functionality.

### 1. Clone the repository

```bash
git clone https://github.com/DnOsoro/bata-sustainability-intelligence.git

cd bata-sustainability-intelligence
```

### 2. Configure the backend

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Install the backend dependencies:

```bash
pip install -r backend/requirements.txt
```

### 3. Configure environment variables

Create a backend environment file:

```bash
touch backend/.env
```

Add the required configuration:

```env
NVIDIA_API_KEY=your_nvidia_api_key
MSINGI_API_KEY=your_msingi_api_key
```

Use the actual variable names expected by the application's configuration and service implementations.

Never commit `.env` files or expose API credentials in frontend code.

### 4. Start the backend

From the repository root:

```bash
PYTHONPATH=backend uvicorn app.main:app --app-dir backend --reload --port 8000
```

Backend health endpoint:

```text
http://127.0.0.1:8000/health
```

### 5. Start the frontend

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

---

## Environment configuration

The application uses environment variables to separate deployment configuration from application source code.

| Variable | Purpose |
|---|---|
| `NVIDIA_API_KEY` | Authentication for NVIDIA Nemotron |
| `MSINGI_API_KEY` | Authentication for MsingiAI Voices |
| `NEXT_PUBLIC_API_BASE_URL` | Optional frontend API base URL |
| `VERCEL` | Used to identify the Vercel deployment environment |

For local development, the frontend can use the local FastAPI backend.

In production, the application uses its deployed API routing configuration.

**Security note:** Only non-secret configuration should be exposed to the frontend. Provider API keys must remain on the backend.

---

## API and application interfaces

The backend provides HTTP interfaces for application functionality.

Known application interfaces include:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Backend health check |
| `POST /api/v1/books` | Book-related API functionality |
| `POST /api/...` | Application API routes, according to registered routers |

The exact available routes can be inspected through the FastAPI OpenAPI documentation after starting the backend:

```text
http://127.0.0.1:8000/docs
```

The AI assistant interface provides conversational access to the sustainability analytics functionality.

---

## Deployment

The application is configured for deployment through Vercel.

The deployment architecture supports the frontend and backend from the same repository through Vercel Services.

### Deployment workflow

```text
Local Development
       |
       v
Git Commit
       |
       v
GitHub Repository
       |
       v
Vercel Deployment
       |
       v
Production Application
```

To publish an update:

```bash
git add <specific-files>

git commit -m "Describe the changes"

git push origin main
```

GitHub pushes trigger the configured Vercel deployment workflow.

Deployment environment variables should be configured through Vercel project settings rather than committed to the repository.

---

## Data governance and security

Sustainability information may contain commercially sensitive operational and supplier information.

A production implementation should therefore incorporate:

- Secure API credential management.
- Authentication and role-based access control.
- Appropriate data access permissions.
- Input validation.
- Audit logging.
- Data lineage and traceability.
- Monitoring and error handling.
- Protection of supplier and operational information.
- Controlled access to generated reports.

AI-generated analysis should remain grounded in validated application data. Where information is unavailable, the assistant should communicate that limitation instead of inventing figures.

---

## Current scope and future improvements

The current implementation demonstrates the main analytics, reporting and AI capabilities using the datasets supplied for the Bata practical assessment.

The next stage would be adapting the solution for operational deployment using authorised company data.

Potential improvements include:

### Production data integration

- Scheduled batch ingestion from approved business systems.
- Event-driven or streaming ingestion where supported.
- Automated data quality checks.
- Incremental data processing.
- Monitoring of ingestion failures and data freshness.

### Enterprise capabilities

- User authentication and permissions.
- Persistent conversation and reporting history.
- Exportable management reports.
- Automated scheduled reporting.
- More advanced supplier risk monitoring.
- Enhanced analytical query planning and chart generation.

### AI and performance

- Optimised analytical context retrieval.
- Data caching.
- More efficient model request handling.
- Streaming AI responses.
- Expanded dynamic visualisation capabilities.
- Improved monitoring of AI response latency and reliability.

These improvements would help evolve the assessment prototype into a more comprehensive enterprise sustainability intelligence solution.

---

## Important data disclaimer

This project was developed as part of the **Bata Shoe Kenya Global Sustainability Data Analyst practical assessment**.

The current dashboard uses the supplied assessment training datasets. The figures displayed should not be interpreted as verified, actual or officially reported Bata operational results.

Connecting the solution to authorised production data sources, validating the business rules with relevant stakeholders and completing appropriate security and operational testing would be necessary before real-world organisational use.

---

## Author

**Danvas Osoro**

Data Engineer | AI Engineer

BSc Mathematics — Jomo Kenyatta University of Agriculture and Technology (JKUAT).

Areas of interest:

- Data Engineering and Analytics.
- Artificial Intelligence and Machine Learning.
- Business Intelligence.
- Data Pipelines and Automation.
- AI-powered Enterprise Applications.

GitHub: [@DnOsoro](https://github.com/DnOsoro)

Project: [Bata Sustainability Intelligence](https://github.com/DnOsoro/bata-sustainability-intelligence)

---

*Built to demonstrate how data engineering and artificial intelligence can make sustainability intelligence more accessible, actionable and useful for business decision-making.*
