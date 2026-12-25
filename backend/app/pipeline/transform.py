import pandas as pd
from loguru import logger


AUDIT_COLUMNS = [
    "Audit_ID",
    "Supplier_ID",
    "Audit_Date",
    "Revision",
    "Score",
    "ZT_Findings",
    "Major_Findings",
    "Minor_Findings",
]


def standardise_firm_a(df):
    """Standardise Firm A audit records."""
    result = df[AUDIT_COLUMNS].copy()
    result["Source_Firm"] = "Firm A"

    return result


def standardise_firm_b(df):
    """Map Firm B's different layout into the common audit structure."""

    column_mapping = {
        "AuditRef": "Audit_ID",
        "VendorCode": "Supplier_ID",
        "VisitDate": "Audit_Date",
        "Version": "Revision",
        "Result": "Score",
        "ZT": "ZT_Findings",
        "MAJ": "Major_Findings",
        "MIN": "Minor_Findings",
    }

    result = df.rename(columns=column_mapping).copy()
    result = result[AUDIT_COLUMNS].copy()

    # Firm B sends scores as fractions: 0.72 becomes 72.
    result["Score"] = pd.to_numeric(
        result["Score"], errors="coerce"
    ) * 100

    # Convert Firm B's text dates, e.g. 2025.01.20.
    result["Audit_Date"] = pd.to_datetime(
        result["Audit_Date"],
        format="%Y.%m.%d",
        errors="coerce",
    )

    result["Source_Firm"] = "Firm B"

    return result


def standardise_late_batch(df):
    """Standardise the late batch, which uses Firm A's layout."""
    result = standardise_firm_a(df)
    result["Source_Firm"] = "Late Batch"

    return result


def standardise_audits(datasets, include_late_batch=False):
    """Combine audit sources without deduplication or filtering."""

    logger.info("Starting audit standardisation")

    firm_a = standardise_firm_a(datasets["firm_a_audits"])
    firm_b = standardise_firm_b(datasets["firm_b_audits"])

    audit_frames = [firm_a, firm_b]

    if include_late_batch:
        late_batch = standardise_late_batch(datasets["late_batch"])
        audit_frames.append(late_batch)

    combined = pd.concat(audit_frames, ignore_index=True)

    # Apply R1 consistently to all supplier IDs.
    combined["Supplier_ID"] = (
        combined["Supplier_ID"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    combined["Audit_ID"] = (
        combined["Audit_ID"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # Ensure scores are numeric, but do not remove invalid scores.
    combined["Score"] = pd.to_numeric(
        combined["Score"], errors="coerce"
    )

    # R3: keep all audit records; flag scores outside 0–100.
    combined["Score_Valid"] = combined["Score"].between(
        0, 100, inclusive="both"
    )

    logger.success(
        "Standardisation complete: {} records",
        len(combined),
    )

    return combined


def deduplicate_audits(audits):
    """Apply R2: retain the highest revision for each Audit_ID."""

    logger.info("Applying audit revision rule")

    before_count = len(audits)

    # Sort by revision so the highest revision is retained.
    ordered = audits.sort_values(
        by=["Audit_ID", "Revision"],
        ascending=[True, False],
        kind="stable",
    )

    deduplicated = ordered.drop_duplicates(
        subset=["Audit_ID"],
        keep="first",
    ).copy()

    removed_count = before_count - len(deduplicated)

    logger.success(
        "Revision rule complete: {} superseded rows removed",
        removed_count,
    )

    logger.info(
        "Remaining audit records: {}",
        len(deduplicated),
    )

    return deduplicated, removed_count


def validate_supplier_ids(audits, suppliers):
    """Apply R4: separate known and unknown supplier audit records."""

    logger.info("Validating audit supplier IDs against master data")

    master = suppliers.copy()
    master["Supplier_ID"] = (
        master["Supplier_ID"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    master_ids = set(master["Supplier_ID"].dropna())

    audit_data = audits.copy()
    audit_data["Supplier_ID"] = (
        audit_data["Supplier_ID"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    valid = audit_data[
        audit_data["Supplier_ID"].isin(master_ids)
    ].copy()

    unknown = audit_data[
        ~audit_data["Supplier_ID"].isin(master_ids)
    ].copy()

    logger.success(
        "Supplier validation complete: {} valid, {} unknown",
        len(valid),
        len(unknown),
    )

    return valid, unknown


def validate_audit_scores(audits):
    """Apply R3: flag invalid scores without removing audit records."""

    logger.info("Validating audit scores")

    result = audits.copy()

    result["Score"] = pd.to_numeric(
        result["Score"],
        errors="coerce",
    )

    result["Score_Valid"] = result["Score"].between(
        0,
        100,
        inclusive="both",
    )

    invalid_scores = result[
        ~result["Score_Valid"]
    ].copy()

    valid_scores = result[
        result["Score_Valid"]
    ].copy()

    logger.success(
        "Score validation complete: {} valid scores, {} invalid scores",
        len(valid_scores),
        len(invalid_scores),
    )

    return result, valid_scores, invalid_scores

def standardise_caps(caps, valid_audits):
    """Clean CAP records and retain only CAPs linked to valid supplier audits."""

    reporting_date = pd.Timestamp("2026-11-30")

    caps = caps.copy()
    valid_audits = valid_audits.copy()

    # Normalise identifiers.
    caps["CAP_ID"] = caps["CAP_ID"].astype(str).str.strip().str.upper()
    caps["Audit_ID"] = caps["Audit_ID"].astype(str).str.strip().str.upper()

    valid_audit_ids = set(
        valid_audits["Audit_ID"].astype(str).str.strip().str.upper()
    )

    # Retain CAPs linked to supplier-valid audits.
    caps["Audit_Match"] = caps["Audit_ID"].isin(valid_audit_ids)

    caps = caps[caps["Audit_Match"]].copy()

    # Standardise dates.
    caps["Due_Date"] = pd.to_datetime(caps["Due_Date"], errors="coerce")
    caps["Closed_Date"] = pd.to_datetime(caps["Closed_Date"], errors="coerce")

    # Derive CAP status.
    caps["CAP_Status"] = caps["Closed_Date"].isna().map({
        True: "Open",
        False: "Closed",
    })

    # Derive overdue status at the reporting date.
    caps["Overdue_Status"] = (
        caps["Closed_Date"].isna()
        & (caps["Due_Date"] < reporting_date)
    )

    # Determine whether closed CAPs were completed on time.
    caps["Closed_On_Time"] = (
        caps["Closed_Date"].notna()
        & (caps["Closed_Date"] <= caps["Due_Date"])
    )

    return caps.reset_index(drop=True)
