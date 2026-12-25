import pandas as pd

from app.pipeline.transform import (
    standardise_firm_b,
    standardise_audits,
    deduplicate_audits,
    validate_supplier_ids,
    validate_audit_scores,
    standardise_caps,
)
from app.pipeline.kpis import calculate_cap_kpis


def sample_audits():
    return pd.DataFrame({
        "Audit_ID": ["A001", "A002", "A003"],
        "Supplier_ID": [" s001 ", "S002", "UNKNOWN"],
        "Audit_Date": pd.to_datetime([
            "2026-01-10",
            "2026-02-10",
            "2026-03-10",
        ]),
        "Revision": [1, 1, 1],
        "Score": [75, 85, 90],
        "ZT_Findings": [0, 1, 0],
        "Major_Findings": [2, 1, 0],
        "Minor_Findings": [3, 2, 1],
        "Source_Firm": ["Firm A", "Firm A", "Firm A"],
    })


def test_firm_b_score_and_date_standardisation():
    raw = pd.DataFrame({
        "AuditRef": ["A101"],
        "VendorCode": ["s001"],
        "VisitDate": ["2026.01.20"],
        "Version": [2],
        "Result": [0.72],
        "ZT": [1],
        "MAJ": [3],
        "MIN": [4],
    })

    result = standardise_firm_b(raw)

    assert result.loc[0, "Score"] == 72
    assert result.loc[0, "Audit_Date"] == pd.Timestamp("2026-01-20")
    assert result.loc[0, "Source_Firm"] == "Firm B"


def test_standardise_audits_normalises_ids_and_flags_invalid_scores():
    firm_a = sample_audits().iloc[[0]].copy()

    firm_b = pd.DataFrame({
        "AuditRef": ["A002"],
        "VendorCode": [" s002 "],
        "VisitDate": ["2026.02.10"],
        "Version": [1],
        "Result": [1.05],
        "ZT": [0],
        "MAJ": [0],
        "MIN": [1],
    })

    result = standardise_audits({
        "firm_a_audits": firm_a,
        "firm_b_audits": firm_b,
    })

    assert result["Supplier_ID"].tolist() == ["S001", "S002"]
    assert result["Audit_ID"].tolist() == ["A001", "A002"]
    assert result["Score"].tolist() == [75, 105]
    assert result["Score_Valid"].tolist() == [True, False]


def test_deduplicate_audits_keeps_highest_revision():
    audits = pd.DataFrame({
        "Audit_ID": ["A001", "A001", "A002"],
        "Revision": [1, 3, 1],
        "Score": [60, 90, 80],
    })

    result, removed = deduplicate_audits(audits)

    assert removed == 1
    assert len(result) == 2
    assert result.loc[result["Audit_ID"] == "A001", "Revision"].iloc[0] == 3
    assert result.loc[result["Audit_ID"] == "A001", "Score"].iloc[0] == 90


def test_supplier_validation_normalises_ids():
    audits = sample_audits()

    suppliers = pd.DataFrame({
        "Supplier_ID": ["S001", " s002 "],
    })

    valid, unknown = validate_supplier_ids(audits, suppliers)

    assert set(valid["Supplier_ID"]) == {"S001", "S002"}
    assert unknown["Supplier_ID"].tolist() == ["UNKNOWN"]


def test_invalid_scores_are_retained_but_separated():
    audits = pd.DataFrame({
        "Audit_ID": ["A001", "A002", "A003", "A004", "A005"],
        "Score": [0, 100, -1, 101, None],
    })

    all_records, valid, invalid = validate_audit_scores(audits)

    assert len(all_records) == 5
    assert len(valid) == 2
    assert len(invalid) == 3
    assert valid["Score"].tolist() == [0, 100]


def test_standardise_caps_filters_and_classifies_records():
    caps = pd.DataFrame({
        "CAP_ID": ["C001", "C002", "C003", "C004"],
        "Audit_ID": ["A001", "A001", "A002", "A999"],
        "Severity": ["Major", "ZT", "Major", "Major"],
        "Due_Date": [
            "2026-11-29",
            "2026-11-30",
            "2026-12-01",
            "2026-11-20",
        ],
        "Closed_Date": [
            None,
            "2026-11-30",
            "2026-11-29",
            None,
        ],
        "Root_Cause": ["Process", "Safety", "Training", "Unknown"],
    })

    valid_audits = pd.DataFrame({
        "Audit_ID": ["A001", "A002"],
    })

    result = standardise_caps(caps, valid_audits)

    assert len(result) == 3
    assert "C004" not in result["CAP_ID"].tolist()

    c001 = result[result["CAP_ID"] == "C001"].iloc[0]
    c002 = result[result["CAP_ID"] == "C002"].iloc[0]
    c003 = result[result["CAP_ID"] == "C003"].iloc[0]

    assert c001["CAP_Status"] == "Open"
    assert c001["Overdue_Status"]
    assert not c001["Closed_On_Time"]

    assert c002["CAP_Status"] == "Closed"
    assert not c002["Overdue_Status"]
    assert c002["Closed_On_Time"]

    assert c003["CAP_Status"] == "Closed"
    assert c003["Closed_On_Time"]


def test_cap_kpis():
    caps = pd.DataFrame({
        "CAP_Status": ["Closed", "Closed", "Open", "Open"],
        "Due_Date": pd.to_datetime([
            "2026-11-20",
            "2026-11-20",
            "2026-11-20",
            "2026-12-10",
        ]),
        "Closed_On_Time": [True, False, False, False],
    })

    result = calculate_cap_kpis(caps)

    assert result["Total_CAPs"] == 4
    assert result["Closed_CAPs"] == 2
    assert result["Open_CAPs"] == 2
    assert result["Overdue_Open_CAPs"] == 1
    assert result["Open_Not_Overdue_CAPs"] == 1
    assert result["Closed_On_Time"] == 1
    assert result["Closed_Late"] == 1
    assert result["On_Time_Closure_Rate_Pct"] == 50.0
