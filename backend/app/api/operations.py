import pandas as pd

from fastapi import APIRouter, HTTPException, Query

from app.config import PROCESSED_DATA_DIR


router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Operations and Safety"],
)


def load_processed_data(filename: str) -> pd.DataFrame:
    path = PROCESSED_DATA_DIR / filename

    if not path.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Processed dataset unavailable: {filename}",
        )

    try:
        return pd.read_parquet(path)
    except (OSError, ValueError):
        raise HTTPException(
            status_code=500,
            detail=f"Unable to read processed dataset: {filename}",
        )


@router.get("/caps/summary")
def get_cap_summary():
    df = load_processed_data("caps_clean.parquet")

    status = (
        df["CAP_Status"]
        .value_counts()
        .to_dict()
    )

    return {
        "total_caps": len(df),
        "closed_caps": int(status.get("Closed", 0)),
        "open_caps": int(status.get("Open", 0)),
        "overdue_open_caps": int(df["Overdue_Status"].sum()),
        "open_not_overdue_caps": int(
            ((df["CAP_Status"] == "Open") & (~df["Overdue_Status"])).sum()
        ),
        "closed_on_time": int(df["Closed_On_Time"].sum()),
        "closed_late": int(
            (
                (df["CAP_Status"] == "Closed")
                & (~df["Closed_On_Time"])
            ).sum()
        ),
        "overall_closure_rate_pct": round(
            status.get("Closed", 0) / len(df) * 100, 2
        ) if len(df) else 0,
        "on_time_closure_rate_pct": round(
            df.loc[df["CAP_Status"] == "Closed", "Closed_On_Time"].mean()
            * 100,
            2,
        ) if status.get("Closed", 0) else 0,
    }


@router.get("/caps/root-causes")
def get_cap_root_causes():
    df = load_processed_data("caps_clean.parquet")

    result = (
        df.assign(
            Root_Cause=df["Root_Cause"].fillna("Not recorded")
        )
        .groupby("Root_Cause")
        .size()
        .reset_index(name="CAP_Count")
        .sort_values("CAP_Count", ascending=False)
    )

    return {
        "total_caps": len(df),
        "data": result.to_dict(orient="records"),
    }


@router.get("/caps/severity")
def get_cap_severity():
    df = load_processed_data("caps_clean.parquet")

    result = (
        df.groupby("Severity")
        .size()
        .reset_index(name="CAP_Count")
        .sort_values("CAP_Count", ascending=False)
    )

    return {
        "total_caps": len(df),
        "data": result.to_dict(orient="records"),
    }


@router.get("/safety/monthly")
def get_monthly_safety(
    year: str = Query(
        default="2026",
        pattern="^(2025|2026|all)$",
    ),
):
    df = load_processed_data("site_environmental.parquet")

    df["Month"] = pd.to_datetime(df["Month"])

    if year != "all":
        df = df[df["Month"].dt.year == int(year)].copy()

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=f"No safety data found for {year}.",
        )

    df["Month_Number"] = pd.to_datetime(df["Month"]).dt.month
    df["Month_Name"] = pd.to_datetime(df["Month"]).dt.strftime("%b")

    result = (
        df.groupby(
            ["Month_Number", "Month_Name"],
            as_index=False,
        )
        .agg(
            LTI=("LTI", "sum"),
            Near_Misses=("Near_Misses", "sum"),
            Hours_Worked=("Hours_Worked", "sum"),
        )
        .sort_values("Month_Number")
    )

    result["LTIFR"] = (
        result["LTI"] * 1_000_000 / result["Hours_Worked"]
    )

    return {
        "year": int(year) if year != "all" else "all",
        "period": "January-November",
        "data": result.round(3).to_dict(orient="records"),
    }


@router.get("/safety/sites")
def get_site_safety(
    year: str = Query(
        default="2026",
        pattern="^(2025|2026|all)$",
    ),
):
    df = load_processed_data("site_environmental.parquet")
    df["Month"] = pd.to_datetime(df["Month"])

    if year != "all":
        df = df[df["Month"].dt.year == int(year)]

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=f"No safety data found for {year}.",
        )

    result = (
        df.groupby(["Site_ID", "Country"], as_index=False)
        .agg(
            LTI=("LTI", "sum"),
            Near_Misses=("Near_Misses", "sum"),
            Hours_Worked=("Hours_Worked", "sum"),
        )
        .sort_values("Site_ID")
    )

    result["LTIFR"] = (
        result["LTI"] * 1_000_000 / result["Hours_Worked"]
    )

    return {
        "year": int(year) if year != "all" else "all",
        "data": result.round(3).to_dict(orient="records"),
    }


# ---------------------------------------------------------
# SUPPLIER PERFORMANCE AND RISK
# ---------------------------------------------------------

@router.get("/suppliers/summary")
def get_supplier_summary():
    suppliers = load_processed_data("suppliers_clean.parquet")
    audits = load_processed_data("audits_clean.parquet")
    latest = load_processed_data("latest_supplier_audits.parquet")

    audits["Audit_Date"] = pd.to_datetime(audits["Audit_Date"])

    period_audits = audits[
        audits["Audit_Date"].between(
            "2025-12-01", "2026-11-30", inclusive="both"
        )
    ]

    covered_count = period_audits["Supplier_ID"].nunique()
    total_suppliers = len(suppliers)

    valid_latest = latest[latest["Score_Valid"]]
    high_risk = suppliers[suppliers["Risk_Status"] == "High Risk"]

    return {
        "total_suppliers": total_suppliers,
        "audited_suppliers": int(covered_count),
        "unaudited_suppliers": int(total_suppliers - covered_count),
        "coverage_pct": round(
            covered_count / total_suppliers * 100, 2
        ) if total_suppliers else 0,
        "average_latest_audit_score": round(
            float(valid_latest["Score"].mean()), 2
        ) if not valid_latest.empty else 0,
        "suppliers_with_latest_zt": int(
            latest.loc[
                latest["ZT_Findings"] >= 1, "Supplier_ID"
            ].nunique()
        ),
        "high_risk_suppliers": len(high_risk),
        "high_risk_annual_spend_usd": int(
            high_risk["Annual_Spend_USD"].sum()
        ),
    }


@router.get("/suppliers/risk-distribution")
def get_supplier_risk_distribution():
    suppliers = load_processed_data("suppliers_clean.parquet")

    result = (
        suppliers.groupby("Risk_Status")
        .size()
        .reset_index(name="Supplier_Count")
    )

    return {
        "total_suppliers": len(suppliers),
        "data": result.to_dict(orient="records"),
    }


@router.get("/suppliers/high-risk")
def get_high_risk_suppliers():
    suppliers = load_processed_data("high_risk_suppliers.parquet")

    suppliers = suppliers.sort_values(
        "Annual_Spend_USD", ascending=False
    )

    return {
        "total_suppliers": len(suppliers),
        "total_annual_spend_usd": int(
            suppliers["Annual_Spend_USD"].sum()
        ),
        "data": suppliers.to_dict(orient="records"),
    }


@router.get("/suppliers")
def get_suppliers(
    country: str | None = Query(default=None, min_length=1),
    risk_status: str | None = Query(
        default=None,
        pattern="^(High Risk|Not High Risk)$",
    ),
):
    suppliers = load_processed_data("suppliers_clean.parquet")

    if country:
        suppliers = suppliers[
            suppliers["Country"].str.casefold()
            == country.strip().casefold()
        ]

    if risk_status:
        suppliers = suppliers[
            suppliers["Risk_Status"] == risk_status
        ]

    suppliers = suppliers.sort_values("Supplier_ID")

    return {
        "total_suppliers": len(suppliers),
        "filters": {
            "country": country,
            "risk_status": risk_status,
        },
        "data": suppliers.to_dict(orient="records"),
    }



# ---------------------------------------------------------
# DATA QUALITY AND VALIDATION
# ---------------------------------------------------------

@router.get("/data-quality")
def get_data_quality():
    import json

    summary_path = PROCESSED_DATA_DIR / "kpi_summary.json"

    if not summary_path.is_file():
        raise HTTPException(
            status_code=503,
            detail="Pipeline summary unavailable. Run the data pipeline first.",
        )

    try:
        with summary_path.open("r", encoding="utf-8") as file:
            summary = json.load(file)
    except (OSError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to read pipeline quality summary.",
        )

    quality_metrics = summary.get("Audit_Quality", {})

    quality_log = load_processed_data("audit_quality_log.parquet")
    invalid_scores = load_processed_data("audits_invalid_scores.parquet")
    unknown_suppliers = load_processed_data("unknown_suppliers.parquet")
    suppliers = load_processed_data("suppliers_clean.parquet")
    audits = load_processed_data("audits_clean.parquet")
    caps = load_processed_data("caps_clean.parquet")

    audits["Audit_Date"] = pd.to_datetime(audits["Audit_Date"])

    period_audits = audits[
        audits["Audit_Date"].between(
            "2025-12-01", "2026-11-30", inclusive="both"
        )
    ]

    audited_suppliers = period_audits["Supplier_ID"].nunique()
    total_suppliers = len(suppliers)

    missing_root_cause = (
        caps["Root_Cause"].isna()
        | caps["Root_Cause"].astype(str).str.strip().str.casefold().isin(
            ["", "not recorded"]
        )
    )

    return {
        "reporting_date": summary.get("Reporting_Date"),
        "summary": quality_metrics,
        "issues": quality_log.fillna("").to_dict(orient="records"),
        "affected_records": {
            "invalid_scores": invalid_scores.fillna("").to_dict(
                orient="records"
            ),
            "unknown_suppliers": unknown_suppliers.fillna("").to_dict(
                orient="records"
            ),
        },
        "additional_checks": {
            "total_suppliers": total_suppliers,
            "audited_suppliers": int(audited_suppliers),
            "unaudited_suppliers": int(
                total_suppliers - audited_suppliers
            ),
            "supplier_coverage_pct": round(
                audited_suppliers / total_suppliers * 100, 2
            ) if total_suppliers else 0,
            "total_caps": len(caps),
            "caps_missing_root_cause": int(missing_root_cause.sum()),
        },
    }
