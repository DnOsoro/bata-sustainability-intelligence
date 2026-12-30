import json
import re

import pandas as pd

from app.config import PROCESSED_DATA_DIR
from app.services.chart_renderer import render_chart_base64
from app.services.ai_assistant import (
    NVIDIA_MODEL,
    get_nvidia_client,
)


CHART_TYPES = {
    "bar",
    "horizontal_bar",
    "line",
    "area",
    "doughnut",
    "pie",
    "scatter",
    "grouped_bar",
    "stacked_bar",
}

DATASETS = {
    "caps": {
        "file": "caps_clean.parquet",
        "dimensions": {
            "CAP_Status": "CAP status",
            "Severity": "CAP severity",
            "Root_Cause": "Root cause",
            "Overdue_Status": "Overdue status",
            "Closed_On_Time": "On-time closure",
        },
        "metrics": {
            "count": ("CAP_ID", "CAP count"),
        },
    },
    "suppliers": {
        "file": "suppliers_clean.parquet",
        "dimensions": {
            "Country": "Country",
            "Tier": "Supplier tier",
            "Category": "Supplier category",
            "Risk_Status": "Risk status",
        },
        "metrics": {
            "count": ("Supplier_ID", "Supplier count"),
            "spend": ("Annual_Spend_USD", "Annual spend (USD)"),
        },
    },
    "high_risk_suppliers": {
        "file": "high_risk_suppliers.parquet",
        "dimensions": {
            "Country": "Country",
            "Tier": "Supplier tier",
            "Category": "Supplier category",
        },
        "metrics": {
            "count": ("Supplier_ID", "High-risk supplier count"),
            "spend": ("Annual_Spend_USD", "Annual spend (USD)"),
        },
    },
    "audits": {
        "file": "audits_clean.parquet",
        "dimensions": {
            "Source_Firm": "Audit firm",
            "Supplier_ID": "Supplier",
            "Score_Valid": "Score validity",
        },
        "metrics": {
            "count": ("Audit_ID", "Audit count"),
            "score": ("Score", "Average audit score"),
            "zt_findings": ("ZT_Findings", "ZT findings"),
            "major_findings": ("Major_Findings", "Major findings"),
            "minor_findings": ("Minor_Findings", "Minor findings"),
        },
    },
    "valid_audits": {
        "file": "audits_valid_scores.parquet",
        "dimensions": {
            "Source_Firm": "Audit firm",
            "Supplier_ID": "Supplier",
        },
        "metrics": {
            "count": ("Audit_ID", "Valid audit count"),
            "score": ("Score", "Average audit score"),
            "zt_findings": ("ZT_Findings", "ZT findings"),
            "major_findings": ("Major_Findings", "Major findings"),
            "minor_findings": ("Minor_Findings", "Minor findings"),
        },
    },
    "environment": {
        "file": "site_environmental.parquet",
        "dimensions": {
            "Country": "Country",
            "Site_ID": "Site",
            "Month": "Month",
        },
        "metrics": {
            "emissions": (
                "Total_Emissions_tCO2e",
                "Emissions (tCO2e)",
            ),
            "intensity": (
                "Emissions_Intensity_kgCO2e_per_Pair",
                "Emissions intensity (kgCO2e per pair)",
            ),
            "pairs": ("Pairs_Produced", "Pairs produced"),
            "electricity": ("Electricity_MWh", "Electricity (MWh)"),
            "diesel": ("Diesel_Litres", "Diesel (litres)"),
            "lti": ("LTI", "Lost-time injuries"),
            "near_misses": ("Near_Misses", "Near misses"),
            "hours": ("Hours_Worked", "Hours worked"),
        },
    },
}


CHART_REQUEST_PATTERN = re.compile(
    r"\b(chart|graph|plot|visuali[sz]e|visual|"
    r"bar chart|line chart|pie chart|doughnut|"
    r"donut|histogram|trend chart)\b",
    re.IGNORECASE,
)

FOLLOW_UP_PATTERN = re.compile(
    r"\b(show|make|turn|convert|display|present)\b.*\b("
    r"that|it|this|same|above)\b|\b"
    r"(as|in)\s+(a\s+)?(chart|graph|plot|bar|line|doughnut)\b",
    re.IGNORECASE,
)


def is_chart_request(message: str, history: list[dict]) -> bool:
    if CHART_REQUEST_PATTERN.search(message):
        return True

    if not FOLLOW_UP_PATTERN.search(message):
        return False

    previous_user_messages = [
        item.get("content", "")
        for item in history[-12:]
        if item.get("role") == "user"
    ]

    previous_assistant_messages = [
        item.get("content", "")
        for item in history[-12:]
        if item.get("role") == "assistant"
    ]

    had_chart_request = any(
        CHART_REQUEST_PATTERN.search(content)
        for content in previous_user_messages
        if isinstance(content, str)
    )

    had_chart_response = any(
        "chart" in content.lower() or "graph" in content.lower()
        for content in previous_assistant_messages
        if isinstance(content, str)
    )

    return had_chart_request or had_chart_response


def _extract_json(content: str) -> dict:
    cleaned = content.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start < 0 or end <= start:
        raise ValueError("The chart request could not be interpreted.")

    result = json.loads(cleaned[start:end + 1])

    if not isinstance(result, dict):
        raise ValueError("Invalid chart instructions.")

    return result


def _resolve_chart_data(intent: dict) -> dict:
    dataset_name = intent.get("dataset")
    chart_type = intent.get("chart_type")
    dimension = intent.get("dimension")
    metric = intent.get("metric")
    aggregation = intent.get("aggregation", "sum")

    if dataset_name not in DATASETS:
        raise ValueError("That chart requires an unsupported dataset.")

    if chart_type not in CHART_TYPES:
        raise ValueError("That chart type is not supported.")

    config = DATASETS[dataset_name]

    if dimension not in config["dimensions"]:
        raise ValueError("The requested chart grouping is unavailable.")

    # Accept the metric key, underlying column, or descriptive metric label.
    if metric not in config["metrics"]:
        requested_metric = str(metric).strip().casefold()
        matching_metric = next(
            (
                metric_name
                for metric_name, (column_name, metric_label) in config["metrics"].items()
                if requested_metric in {
                    str(column_name).strip().casefold(),
                    str(metric_label).strip().casefold(),
                }
            ),
            None,
        )

        if matching_metric is None:
            raise ValueError("The requested chart measure is unavailable.")

        metric = matching_metric

    if aggregation not in {"sum", "mean", "count"}:
        raise ValueError("The requested aggregation is unavailable.")

    path = PROCESSED_DATA_DIR / config["file"]

    if not path.is_file():
        raise ValueError("The required assessment dataset is unavailable.")

    df = pd.read_parquet(path)

    metric_column, metric_label = config["metrics"][metric]

    required_columns = {dimension, metric_column}
    if not required_columns.issubset(df.columns):
        raise ValueError("The requested chart fields are unavailable.")

    working = df[[dimension, metric_column]].copy()
    working = working.dropna(subset=[dimension])

    if metric == "score":
        working = working[
            pd.to_numeric(working[metric_column], errors="coerce").between(
                0, 100
            )
        ]

    if aggregation == "count":
        working = working.dropna(subset=[metric_column])
    else:
        working[metric_column] = pd.to_numeric(
            working[metric_column],
            errors="coerce",
        )
        working = working.dropna(subset=[metric_column])

    if working.empty:
        raise ValueError("There is no valid data for this chart.")

    if dimension == "Month":
        working[dimension] = (
            pd.to_datetime(working[dimension])
            .dt.strftime("%Y-%m")
        )

    if dimension in {"Overdue_Status", "Closed_On_Time", "Score_Valid"}:
        working[dimension] = working[dimension].map({
            True: "Yes",
            False: "No",
        })

    if aggregation == "count":
        grouped = working.groupby(
            dimension,
            dropna=False,
        ).size()
    elif aggregation == "mean":
        grouped = working.groupby(
            dimension,
            dropna=False,
        )[metric_column].mean()
    else:
        grouped = working.groupby(
            dimension,
            dropna=False,
        )[metric_column].sum()

    result = grouped.reset_index(name="value")

    if dimension == "Month":
        result = result.sort_values(dimension)
    else:
        result = result.sort_values("value", ascending=False)

    result = result.head(15)

    data = [
        {
            "label": str(row[dimension]),
            "value": round(float(row["value"]), 3),
        }
        for _, row in result.iterrows()
    ]

    if not data:
        raise ValueError("No chart values could be calculated.")

    dimension_label = config["dimensions"][dimension]

    title = intent.get("title")
    if not isinstance(title, str) or not title.strip():
        title = f"{metric_label} by {dimension_label}"

    spec = {
        "type": chart_type,
        "title": title[:120],
        "x_label": dimension_label,
        "y_label": metric_label,
        "data": data,
    }
    if chart_type in {"pie", "scatter", "grouped_bar", "stacked_bar"}:
        try:
            img_b64 = render_chart_base64(spec)
            if img_b64:
                spec["image_base64"] = img_b64
        except Exception:
            pass
    return spec


def generate_chart_spec(
    message: str,
    history: list[dict],
) -> dict | None:
    if not is_chart_request(message, history):
        return None

    dataset_catalogue = {
        name: {
            "dimensions": config["dimensions"],
            "metrics": config["metrics"],
        }
        for name, config in DATASETS.items()
    }

    conversation = []
    for item in history[-8:]:
        role = item.get("role")
        content = item.get("content")

        if role in {"user", "assistant"} and isinstance(content, str):
            conversation.append({
                "role": role,
                "content": content[:1500],
            })

    prompt = [
        {
            "role": "system",
            "content": (
                "You interpret chart requests for a sustainability "
                "assessment dashboard. Return ONLY one JSON object. "
                "Do not include markdown or explanations. "
                "Choose only datasets, dimensions and metrics from "
                "the supplied catalogue. Never invent data fields. "
                "Choose a chart type from: bar, horizontal_bar, line, "
                "area, doughnut. Use doughnut for a pie/donut request. "
                "Use aggregation sum for totals, mean for averages, "
                "and count for record counts. For score, use valid_audits "
                "when the user asks about valid audit scores or averages. "
                "Use audits when the user asks about all supplier-valid "
                "audit records, score validity or invalid scores. "
                "For monthly trends use environment and Month. "
                "For CAP questions use caps. For supplier questions use "
                "suppliers or high_risk_suppliers as appropriate. "
                "For audit findings use audits or valid_audits. "
                "Use this exact JSON structure: "
                '{"dataset":"...", "chart_type":"...", '
                '"dimension":"...", "metric":"...", '
                '"aggregation":"sum|mean|count", "title":"..."} '
                "If the requested information cannot be represented "
                "using the catalogue, return "
                '{"unsupported":true}.'
            ),
        },
        {
            "role": "user",
            "content": (
                "AVAILABLE DATA CATALOGUE:\n"
                + json.dumps(dataset_catalogue, ensure_ascii=False)
                + "\n\nCONVERSATION:\n"
                + json.dumps(conversation, ensure_ascii=False)
                + "\n\nCURRENT REQUEST:\n"
                + message
            ),
        },
    ]

    try:
        response = get_nvidia_client().chat.completions.create(
            model=NVIDIA_MODEL,
            messages=prompt,
            temperature=0,
            max_tokens=150,
            extra_body={
                "chat_template_kwargs": {
                    "enable_thinking": False
                }
            },
        )

        choice = response.choices[0]
        message_response = choice.message
        content = message_response.content

        print(
            "[CHART_GENERATOR] Finish reason:",
            choice.finish_reason,
            flush=True,
        )
        print(
            "[CHART_GENERATOR] Message fields:",
            list(message_response.model_dump().keys()),
            flush=True,
        )
        print(
            "[CHART_GENERATOR] Completion tokens:",
            getattr(response.usage, "completion_tokens", None),
            flush=True,
        )
        print(
            "[CHART_GENERATOR] Content available:",
            content is not None,
            flush=True,
        )

        if not content:
            return None

        intent = _extract_json(content)

        print(
            "[CHART_GENERATOR] Parsed chart intent:",
            repr(intent),
            flush=True,
        )

        if intent.get("unsupported") is True:
            return None

        return _resolve_chart_data(intent)

    except Exception as exc:
        print(
            f"[CHART_GENERATOR] ERROR: {type(exc).__name__}: {exc}",
            flush=True,
        )
        # A chart failure must not prevent the normal assistant response.
        return None
