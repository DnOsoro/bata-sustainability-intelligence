import pandas as pd
import pytest

from app.pipeline.supplier_kpis import calculate_supplier_kpis
from app.pipeline.environment import (
    extract_emission_factors,
    standardise_site_data,
    calculate_environmental_kpis,
)


def test_supplier_coverage_and_high_risk_calculation():
    suppliers = pd.DataFrame({
        "Supplier_ID": ["S001", "S002", "S003", "S004"],
        "Annual_Spend_USD": [100000, 200000, 300000, 400000],
    })

    audits = pd.DataFrame({
        "Audit_ID": ["A001", "A002", "A003", "A004", "A005"],
        "Supplier_ID": ["S001", "S002", "S003", "S001", "S004"],
        "Audit_Date": [
            "2026-01-10",
            "2026-02-10",
            "2025-11-20",
            "2026-10-10",
            "2026-12-01",
        ],
        "Score": [50, 60, 40, 80, 30],
        "ZT_Findings": [0, 0, 1, 0, 0],
    })

    result = calculate_supplier_kpis(suppliers, audits)

    # Only S001 and S002 have audits during the reporting period.
    assert result["Supplier_Coverage_Count"] == 2
    assert result["Supplier_Coverage_Pct"] == 50.0

    # Latest S001 score is 80, so the older score of 50 is not used.
    # S002 has score 60, which is not high risk.
    # S003 has an older audit outside the period, but latest ZT is 1.
    # S004's audit is after the reporting date and is not high risk.
    assert result["Average_Latest_Audit_Score"] == 60.0
    assert result["Suppliers_With_Latest_ZT"] == 1

    assert result["High_Risk_Supplier_Count"] == 1
    assert result["High_Risk_Annual_Spend_USD"] == 300000

    risky_ids = set(
        result["High_Risk_Suppliers"]["Supplier_ID"]
    )
    assert risky_ids == {"S003"}


def test_invalid_latest_score_is_excluded_from_average():
    suppliers = pd.DataFrame({
        "Supplier_ID": ["S001", "S002"],
        "Annual_Spend_USD": [100000, 200000],
    })

    audits = pd.DataFrame({
        "Audit_ID": ["A001", "A002"],
        "Supplier_ID": ["S001", "S002"],
        "Audit_Date": ["2026-01-10", "2026-02-10"],
        "Score": [105, 80],
        "ZT_Findings": [0, 1],
    })

    result = calculate_supplier_kpis(suppliers, audits)

    assert result["Average_Latest_Audit_Score"] == 80.0
    assert result["High_Risk_Supplier_Count"] == 1
    assert result["High_Risk_Annual_Spend_USD"] == 200000


def test_extract_emission_factors():
    factors = pd.DataFrame({
        "Country": [
            "Kenya",
            "India",
            "Bangladesh",
            "Vietnam",
            None,
            "Diesel (all countries): kgCO2e per litre",
            2.68,
        ],
        "kgCO2e_per_kWh": [
            0.12, 0.71, 0.62, 0.66, None, None, None
        ],
    })

    electricity, diesel = extract_emission_factors(factors)

    assert electricity == {
        "Kenya": 0.12,
        "India": 0.71,
        "Bangladesh": 0.62,
        "Vietnam": 0.66,
    }
    assert diesel == 2.68


def test_missing_emission_factor_is_rejected():
    factors = pd.DataFrame({
        "Country": ["Kenya", "India", "Bangladesh", "Diesel"],
        "kgCO2e_per_kWh": [0.12, 0.71, 0.62, 2.68],
    })

    with pytest.raises(ValueError, match="missing"):
        extract_emission_factors(factors)


def test_site_data_unit_conversion_and_emissions():
    site_data = pd.DataFrame({
        "Site_ID": [" site01 ", "site02"],
        "Country": ["Kenya", "India"],
        "Month": ["2026-01-01", "2026-01-01"],
        "Electricity": [1000, 2],
        "Electricity_Unit": ["kWh", "MWh"],
        "Diesel_Litres": [100, 100],
        "Pairs_Produced": [1000, 1000],
        "Hours_Worked": [10000, 10000],
        "LTI": [1, 0],
        "Near_Misses": [5, 3],
    })

    result = standardise_site_data(
        site_data,
        {
            "Kenya": 0.12,
            "India": 0.71,
            "Bangladesh": 0.62,
            "Vietnam": 0.66,
        },
        2.68,
    )

    assert result["Site_ID"].tolist() == ["SITE01", "SITE02"]
    assert result["Electricity_MWh"].tolist() == [1.0, 2.0]

    assert result.loc[0, "Electricity_Emissions_kgCO2e"] == 120
    assert result.loc[1, "Electricity_Emissions_kgCO2e"] == 1420

    assert result.loc[0, "Diesel_Emissions_kgCO2e"] == 268
    assert result.loc[1, "Diesel_Emissions_kgCO2e"] == 268

    assert result.loc[0, "Total_Emissions_kgCO2e"] == 388
    assert result.loc[1, "Total_Emissions_kgCO2e"] == 1688


def test_unsupported_electricity_unit_is_rejected():
    site_data = pd.DataFrame({
        "Site_ID": ["SITE01"],
        "Country": ["Kenya"],
        "Month": ["2026-01-01"],
        "Electricity": [1000],
        "Electricity_Unit": ["KVA"],
        "Diesel_Litres": [100],
        "Pairs_Produced": [1000],
        "Hours_Worked": [10000],
        "LTI": [1],
        "Near_Misses": [5],
    })

    with pytest.raises(ValueError, match="Unsupported electricity unit"):
        standardise_site_data(
            site_data,
            {"Kenya": 0.12},
            2.68,
        )


def test_environmental_and_safety_kpis():
    rows = []

    for year in [2025, 2026]:
        for month in range(1, 12):
            rows.append({
                "Month": pd.Timestamp(year, month, 1),
                "Electricity_MWh": 100,
                "Diesel_Litres": 1000,
                "Total_Emissions_kgCO2e": 100000,
                "Pairs_Produced": 100000,
                "LTI": 2,
                "Hours_Worked": 100000,
                "Near_Misses": 10,
            })

    site_data = pd.DataFrame(rows)

    result = calculate_environmental_kpis(site_data)

    assert result["2025"]["Total_Emissions_tCO2e"] == 1100
    assert result["2026"]["Total_Emissions_tCO2e"] == 1100

    assert result["2026"]["Electricity_MWh"] == 1100
    assert result["2026"]["Diesel_Litres"] == 11000

    assert result["2026"]["Emissions_Intensity_kgCO2e_per_Pair"] == 1.0
    assert result["Intensity_Change_Pct"] == 0.0
    assert result["LTIFR_2026"] == 20.0
