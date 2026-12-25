import json
from pathlib import Path

import pandas as pd
from loguru import logger

from app.config import PROCESSED_DATA_DIR
from app.pipeline.extract import load_source_workbook
from app.pipeline.transform import (
    standardise_audits,
    deduplicate_audits,
    validate_supplier_ids,
    validate_audit_scores,
    standardise_caps,
)
from app.pipeline.quality import build_audit_quality_log
from app.pipeline.kpis import calculate_cap_kpis
from app.pipeline.supplier_kpis import calculate_supplier_kpis
from app.pipeline.environment import (
    extract_emission_factors,
    standardise_site_data,
    calculate_environmental_kpis,
)


def save_parquet(dataframe, filename):
    """Save a processed DataFrame as a Parquet file."""
    output_path = PROCESSED_DATA_DIR / filename
    dataframe.to_parquet(output_path, index=False)
    logger.success(
        "Saved {}: {} rows, {} columns",
        filename,
        len(dataframe),
        len(dataframe.columns),
    )
    return output_path


def run_pipeline():
    """Execute the complete Bata sustainability data pipeline."""

    logger.info("=" * 65)
    logger.info("BATA SUSTAINABILITY INTELLIGENCE PIPELINE")
    logger.info("=" * 65)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------
    # 1. EXTRACT
    # ---------------------------------------------------------
    logger.info("STEP 1: Extracting source workbook")

    datasets = load_source_workbook()

    suppliers = datasets["suppliers"].copy()

    # ---------------------------------------------------------
    # 2. AUDIT STANDARDISATION
    # ---------------------------------------------------------
    logger.info("STEP 2: Standardising and combining audit records")

    combined_audits = standardise_audits(
        datasets,
        include_late_batch=True,
    )

    # ---------------------------------------------------------
    # 3. AUDIT REVISION DEDUPLICATION
    # ---------------------------------------------------------
    logger.info("STEP 3: Applying audit revision rules")

    deduplicated_audits, removed_revisions = deduplicate_audits(
        combined_audits
    )

    # ---------------------------------------------------------
    # 4. SUPPLIER VALIDATION
    # ---------------------------------------------------------
    logger.info("STEP 4: Validating supplier IDs")

    supplier_valid_audits, unknown_suppliers = validate_supplier_ids(
        deduplicated_audits,
        suppliers,
    )

    # ---------------------------------------------------------
    # 5. SCORE VALIDATION
    # ---------------------------------------------------------
    logger.info("STEP 5: Validating audit scores")

    all_valid_audits, valid_scores, invalid_scores = (
        validate_audit_scores(supplier_valid_audits)
    )

    # ---------------------------------------------------------
    # 6. DATA QUALITY LOG
    # ---------------------------------------------------------
    logger.info("STEP 6: Building audit quality log")

    quality_log = build_audit_quality_log(
        original_audits=combined_audits,
        deduplicated_audits=deduplicated_audits,
        unknown_suppliers=unknown_suppliers,
        invalid_scores=invalid_scores,
    )

    # ---------------------------------------------------------
    # 7. CAP PROCESSING
    # ---------------------------------------------------------
    logger.info("STEP 7: Processing corrective action plans")

    # Keep supplier-valid audits, including records with invalid scores.
    clean_caps = standardise_caps(
        datasets["caps"],
        all_valid_audits,
    )

    cap_kpis = calculate_cap_kpis(clean_caps)

    # ---------------------------------------------------------
    # 8. SUPPLIER PERFORMANCE AND RISK
    # ---------------------------------------------------------
    logger.info("STEP 8: Calculating supplier KPIs and risk")

    supplier_results = calculate_supplier_kpis(
        suppliers,
        all_valid_audits,
    )

    supplier_kpis = {
        key: value
        for key, value in supplier_results.items()
        if not isinstance(value, pd.DataFrame)
    }

    latest_audits = supplier_results["Latest_Audits"]
    high_risk_suppliers = supplier_results["High_Risk_Suppliers"]
    all_suppliers = supplier_results["All_Suppliers"]

    # ---------------------------------------------------------
    # 9. ENVIRONMENTAL AND SAFETY PROCESSING
    # ---------------------------------------------------------
    logger.info("STEP 9: Processing environmental and safety data")

    electricity_factors, diesel_factor = extract_emission_factors(
        datasets["emission_factors"]
    )

    site_environmental = standardise_site_data(
        datasets["site_monthly"],
        electricity_factors,
        diesel_factor,
    )

    environmental_kpis = calculate_environmental_kpis(
        site_environmental
    )

    # ---------------------------------------------------------
    # 10. DATA QUALITY METRICS
    # ---------------------------------------------------------
    audit_quality_metrics = {
        "Original_Audit_Rows": int(len(combined_audits)),
        "Superseded_Rows_Removed": int(removed_revisions),
        "After_Deduplication": int(len(deduplicated_audits)),
        "Unknown_Supplier_Rows": int(len(unknown_suppliers)),
        "Supplier_Valid_Audit_Rows": int(len(all_valid_audits)),
        "Valid_Score_Rows": int(len(valid_scores)),
        "Invalid_Score_Rows": int(len(invalid_scores)),
    }

    # ---------------------------------------------------------
    # 11. EXPORT PROCESSED DATASETS
    # ---------------------------------------------------------
    logger.info("STEP 10: Exporting processed datasets")

    save_parquet(
        combined_audits,
        "audits_combined.parquet",
    )

    save_parquet(
        deduplicated_audits,
        "audits_deduplicated.parquet",
    )

    save_parquet(
        all_valid_audits,
        "audits_clean.parquet",
    )

    save_parquet(
        valid_scores,
        "audits_valid_scores.parquet",
    )

    save_parquet(
        invalid_scores,
        "audits_invalid_scores.parquet",
    )

    save_parquet(
        unknown_suppliers,
        "unknown_suppliers.parquet",
    )

    save_parquet(
        quality_log,
        "audit_quality_log.parquet",
    )

    save_parquet(
        clean_caps,
        "caps_clean.parquet",
    )

    save_parquet(
        latest_audits,
        "latest_supplier_audits.parquet",
    )

    save_parquet(
        high_risk_suppliers,
        "high_risk_suppliers.parquet",
    )

    save_parquet(
        all_suppliers,
        "suppliers_clean.parquet",
    )

    save_parquet(
        site_environmental,
        "site_environmental.parquet",
    )

    # ---------------------------------------------------------
    # 12. CONSOLIDATED KPI EXPORT
    # ---------------------------------------------------------
    logger.info("STEP 11: Exporting consolidated KPI summary")

    summary = {
        "Reporting_Date": "2026-11-30",
        "Audit_Quality": audit_quality_metrics,
        "Supplier_KPIs": supplier_kpis,
        "CAP_KPIs": cap_kpis,
        "Environmental_and_Safety_KPIs": environmental_kpis,
        "Emission_Factors": {
            "Electricity_kgCO2e_per_kWh": electricity_factors,
            "Diesel_kgCO2e_per_Litre": diesel_factor,
            "Note": "Illustrative assessment values, not official reporting factors.",
        },
    }

    summary_path = PROCESSED_DATA_DIR / "kpi_summary.json"

    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4, default=str)

    logger.success("Saved consolidated KPI summary: kpi_summary.json")

    # ---------------------------------------------------------
    # 13. FINAL VALIDATION
    # ---------------------------------------------------------
    assert len(combined_audits) == 112
    assert removed_revisions == 8
    assert len(deduplicated_audits) == 104
    assert len(unknown_suppliers) == 4
    assert len(all_valid_audits) == 100
    assert len(valid_scores) == 98
    assert len(invalid_scores) == 2
    assert len(clean_caps) == 165
    assert len(site_environmental) == 110

    assert supplier_kpis["High_Risk_Supplier_Count"] == 9
    assert environmental_kpis["Intensity_Change_Pct"] == -2.47
    assert environmental_kpis["2026"]["Total_Emissions_tCO2e"] == 9640.06

    logger.success("=" * 65)
    logger.success("ALL PIPELINE VALIDATION CHECKS PASSED")
    logger.success("=" * 65)

    print("\nBATA SUSTAINABILITY PIPELINE SUMMARY")
    print("=" * 55)

    print("\nAUDIT QUALITY")
    for key, value in audit_quality_metrics.items():
        print(f"{key:<30} {value}")

    print("\nSUPPLIER KPIs")
    for key, value in supplier_kpis.items():
        print(f"{key:<35} {value}")

    print("\nCAP KPIs")
    for key, value in cap_kpis.items():
        print(f"{key:<35} {value}")

    print("\nENVIRONMENTAL AND SAFETY KPIs")
    print(
        "2026 Total Emissions (tCO2e):",
        environmental_kpis["2026"]["Total_Emissions_tCO2e"],
    )
    print(
        "2026 Emissions Intensity:",
        round(
            environmental_kpis["2026"][
                "Emissions_Intensity_kgCO2e_per_Pair"
            ],
            4,
        ),
    )
    print(
        "Intensity Change (%):",
        environmental_kpis["Intensity_Change_Pct"],
    )
    print(
        "2026 LTIFR:",
        environmental_kpis["LTIFR_2026"],
    )

    print("\nKPI SUMMARY FILE:")
    print(summary_path)

    return summary


if __name__ == "__main__":
    run_pipeline()
