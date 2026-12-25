import pandas as pd


REPORTING_START = pd.Timestamp("2025-12-01")
REPORTING_DATE = pd.Timestamp("2026-11-30")


def calculate_supplier_kpis(suppliers, audits):
    """Calculate supplier coverage, latest audit performance and risk."""

    master = suppliers.copy()
    audit_data = audits.copy()

    master["Supplier_ID"] = (
        master["Supplier_ID"].astype("string").str.strip().str.upper()
    )

    audit_data["Supplier_ID"] = (
        audit_data["Supplier_ID"].astype("string").str.strip().str.upper()
    )

    audit_data["Audit_Date"] = pd.to_datetime(
        audit_data["Audit_Date"], errors="coerce"
    )

    audit_data["Score"] = pd.to_numeric(
        audit_data["Score"], errors="coerce"
    )

    audit_data["ZT_Findings"] = pd.to_numeric(
        audit_data["ZT_Findings"], errors="coerce"
    )

    # Coverage: valid supplier audits in the assessment period.
    period_audits = audit_data[
        audit_data["Audit_Date"].between(
            REPORTING_START, REPORTING_DATE, inclusive="both"
        )
    ]

    covered_suppliers = period_audits["Supplier_ID"].nunique()

    coverage_pct = (
        covered_suppliers / len(master) * 100 if len(master) else 0
    )

    # Latest audit as at the assessment reporting date.
    # Future-dated audits must not affect the reporting snapshot.
    eligible_latest_audits = audit_data[
        audit_data["Audit_Date"].notna()
        & (audit_data["Audit_Date"] <= REPORTING_DATE)
    ]

    latest_audits = (
        eligible_latest_audits.sort_values(
            ["Audit_Date", "Audit_ID"],
            ascending=[False, True],
            kind="stable",
        )
        .drop_duplicates("Supplier_ID", keep="first")
        .copy()
    )

    # A valid score must be within the 0–100 range.
    latest_audits["Score_Valid"] = latest_audits["Score"].between(
        0, 100, inclusive="both"
    )

    latest_valid_scores = latest_audits[
        latest_audits["Score_Valid"]
    ]

    average_latest_score = (
        latest_valid_scores["Score"].mean()
        if not latest_valid_scores.empty else 0
    )

    # ZT risk is based on the supplier's latest audit.
    latest_zt_suppliers = latest_audits[
        latest_audits["ZT_Findings"] >= 1
    ]

    # High risk: latest valid score below 60 OR latest audit has ZT.
    high_risk_ids = set(
        latest_audits.loc[
            (
                latest_audits["Score_Valid"]
                & (latest_audits["Score"] < 60)
            )
            | (latest_audits["ZT_Findings"] >= 1),
            "Supplier_ID",
        ]
    )

    master["Risk_Status"] = master["Supplier_ID"].map(
        lambda supplier_id: (
            "High Risk" if supplier_id in high_risk_ids
            else "Not High Risk"
        )
    )

    high_risk_suppliers = master[
        master["Risk_Status"] == "High Risk"
    ].copy()

    return {
        "Supplier_Coverage_Count": int(covered_suppliers),
        "Supplier_Coverage_Pct": round(coverage_pct, 2),
        "Average_Latest_Audit_Score": round(
            float(average_latest_score), 2
        ),
        "Suppliers_With_Latest_ZT": int(
            latest_zt_suppliers["Supplier_ID"].nunique()
        ),
        "High_Risk_Supplier_Count": int(len(high_risk_suppliers)),
        "High_Risk_Annual_Spend_USD": int(
            high_risk_suppliers["Annual_Spend_USD"].sum()
        ),
        "Latest_Audits": latest_audits,
        "High_Risk_Suppliers": high_risk_suppliers,
        "All_Suppliers": master,
    }
