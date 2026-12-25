import pandas as pd


def build_audit_quality_log(
    original_audits,
    deduplicated_audits,
    unknown_suppliers,
    invalid_scores,
):
    """Build an audit data-quality log for assessment requirements."""

    issues = [
        {
            "Issue_Type": "Superseded audit revision",
            "Rows_Affected": (
                len(original_audits) - len(deduplicated_audits)
            ),
            "Treatment": "Retained highest revision per Audit_ID",
            "Source_Owner": "Audit data providers",
        },
        {
            "Issue_Type": "Unknown supplier ID",
            "Rows_Affected": len(unknown_suppliers),
            "Treatment": "Excluded from supplier and CAP analysis",
            "Source_Owner": "Supplier master data owner",
        },
        {
            "Issue_Type": "Invalid audit score",
            "Rows_Affected": len(invalid_scores),
            "Treatment": "Retained audit; excluded score from averages",
            "Source_Owner": "Audit data providers",
        },
    ]

    quality_log = pd.DataFrame(issues)

    return quality_log
