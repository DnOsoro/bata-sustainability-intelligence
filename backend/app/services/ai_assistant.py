import json
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from app.config import PROCESSED_DATA_DIR, PROJECT_ROOT


# Load credentials from the backend environment file.
load_dotenv(PROJECT_ROOT / "backend" / ".env")

NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"


class AssistantConfigurationError(Exception):
    """Raised when the AI provider is not configured."""


class AssistantProviderError(Exception):
    """Raised when the AI provider cannot complete a request."""


def get_nvidia_client() -> OpenAI:
    api_key = os.getenv("NVIDIA_API_KEY")

    if not api_key:
        raise AssistantConfigurationError(
            "NVIDIA API key is not configured."
        )

    return OpenAI(
        api_key=api_key,
        base_url=NVIDIA_BASE_URL,
        timeout=60.0,
        max_retries=1,
    )


def _load_parquet(filename: str) -> pd.DataFrame:
    path = PROCESSED_DATA_DIR / filename

    if not path.is_file():
        return pd.DataFrame()

    try:
        return pd.read_parquet(path)
    except (OSError, ValueError):
        return pd.DataFrame()


def load_assessment_context() -> dict:
    """
    Load verified assessment results for the AI assistant.

    The KPI summary is the primary source for dashboard figures.
    Supporting datasets provide supplier and operational detail.
    """
    summary_path = PROCESSED_DATA_DIR / "kpi_summary.json"

    if not summary_path.is_file():
        raise AssistantConfigurationError(
            "Assessment KPI summary is unavailable."
        )

    try:
        summary = json.loads(
            summary_path.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        raise AssistantConfigurationError(
            "Unable to load the assessment KPI summary."
        ) from exc

    high_risk = _load_parquet("high_risk_suppliers.parquet")
    caps = _load_parquet("caps_clean.parquet")
    environmental = _load_parquet("site_environmental.parquet")

    supplier_columns = [
        "Supplier_ID",
        "Supplier_Name",
        "Country",
        "Tier",
        "Category",
        "Annual_Spend_USD",
        "Risk_Status",
    ]

    if not high_risk.empty:
        available = [
            column for column in supplier_columns
            if column in high_risk.columns
        ]
        high_risk = high_risk[available].copy()
        high_risk = high_risk.sort_values(
            "Annual_Spend_USD",
            ascending=False,
        )

    cap_summary = {}

    if not caps.empty:
        if "Root_Cause" in caps.columns:
            cap_summary["by_root_cause"] = (
                caps["Root_Cause"]
                .fillna("Not specified")
                .value_counts()
                .to_dict()
            )

        if "Severity" in caps.columns:
            cap_summary["by_severity"] = (
                caps["Severity"]
                .fillna("Not specified")
                .value_counts()
                .to_dict()
            )

        if "CAP_Status" in caps.columns:
            cap_summary["by_status"] = (
                caps["CAP_Status"]
                .fillna("Not specified")
                .value_counts()
                .to_dict()
            )

    site_summary = []

    if not environmental.empty and "Month" in environmental.columns:
        environmental = environmental.copy()
        environmental["Month"] = pd.to_datetime(
            environmental["Month"],
            errors="coerce",
        )
        current_year = environmental[
            environmental["Month"].dt.year == 2026
        ]

        if not current_year.empty:
            grouping = ["Country"]
            metrics = [
                column for column in [
                    "Electricity_MWh",
                    "Diesel_Litres",
                    "Pairs_Produced",
                    "Total_Emissions_tCO2e",
                    "LTI",
                    "Hours_Worked",
                    "Near_Misses",
                ]
                if column in current_year.columns
            ]

            if metrics:
                site_summary = (
                    current_year.groupby(grouping)[metrics]
                    .sum()
                    .round(3)
                    .reset_index()
                    .to_dict(orient="records")
                )

    return {
        "data_source": (
            "Supplied Bata Sustainability Data Analyst practical "
            "assessment workbook and its processed datasets."
        ),
        "reporting_date": summary.get("Reporting_Date"),
        "reporting_period": "January-November",
        "kpis": summary,
        "high_risk_suppliers": (
            high_risk.to_dict(orient="records")
            if not high_risk.empty else []
        ),
        "cap_analysis": cap_summary,
        "environmental_and_safety_by_country_2026": site_summary,
        "data_notes": [
            "Assessment data is not represented as official company reporting.",
            "Emission factors are illustrative assessment values, not official reporting factors.",
            "Invalid audit scores are excluded from score averages.",
            "Unknown supplier audit records are excluded from supplier risk calculations.",
            "The reporting period ends on 30 November 2026.",
            "No December 2026 results are included.",
        ],
    }


SYSTEM_PROMPT = """
You are Bata Sustainability Analyst, an AI assistant for interpreting
the supplied Bata sustainability practical assessment data.

GROUNDING RULES:
1. Use the supplied assessment context as the source of truth for
   assessment-specific figures.
2. Never invent figures, supplier names, audit results, CAP details,
   site performance, or trends.
3. Distinguish clearly between supplied assessment data and general
   recommendations or explanations.
4. Do not describe the assessment data as official company-reported data.
5. The supplied emission factors are illustrative assessment values,
   not official reporting factors.
6. The reporting date is 30 November 2026. The reporting period is
   January to November 2026, with 2025 available for comparison.
7. Do not include December 2026 results or imply that the full year
   is covered.
8. Invalid audit scores are excluded from score averages.
9. Unknown supplier audit records are excluded from supplier risk
   calculations.
10. Explain calculations and units when useful.
11. If the available context does not contain the answer, say so
    clearly instead of guessing.
12. Give practical, prioritised recommendations when asked.
13. Keep answers clear, professional, and suitable for management.

Respond in the language requested by the user.
"""


def generate_assistant_response(
    message: str,
    history: list[dict],
    language: str = "English",
) -> str:
    if not message.strip():
        raise ValueError("Message cannot be empty.")

    context = load_assessment_context()
    client = get_nvidia_client()

    messages = [
        {
            "role": "system",
            "content": (
                SYSTEM_PROMPT
                + "\n\nRESPONSE LANGUAGE: "
                + language
                + "\n\nASSESSMENT CONTEXT:\n"
                + json.dumps(context, default=str, ensure_ascii=False)
            ),
        }
    ]

    for item in history[-12:]:
        role = item.get("role")
        content = item.get("content")

        if role in ("user", "assistant") and isinstance(content, str):
            if content.strip():
                messages.append({
                    "role": role,
                    "content": content[:4000],
                })

    messages.append({
        "role": "user",
        "content": message.strip(),
    })

    try:
        response = client.chat.completions.create(
            model=NVIDIA_MODEL,
            messages=messages,
            temperature=0.2,
            max_tokens=1800,
        )

        answer = response.choices[0].message.content

        if not answer or not answer.strip():
            raise AssistantProviderError(
                "The AI provider returned an empty response."
            )

        return answer.strip()

    except AssistantProviderError:
        raise
    except Exception as exc:
        raise AssistantProviderError(
            "The AI service could not complete the request."
        ) from exc
