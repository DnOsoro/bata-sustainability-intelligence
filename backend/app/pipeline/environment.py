import pandas as pd


REPORTING_DATE = pd.Timestamp("2026-11-30")
def extract_emission_factors(factors):
    """Extract electricity and diesel factors from the source worksheet."""

    factors = factors.copy()

    electricity_factors = {}

    for _, row in factors.iterrows():
        country = str(row["Country"]).strip()
        factor = row["kgCO2e_per_kWh"]

        if country in ["Kenya", "India", "Bangladesh", "Vietnam"]:
            if pd.isna(factor) or float(factor) <= 0:
                raise ValueError(
                    f"Invalid electricity emission factor for {country}"
                )

            electricity_factors[country] = float(factor)

    expected_countries = {"Kenya", "India", "Bangladesh", "Vietnam"}

    if set(electricity_factors) != expected_countries:
        raise ValueError("One or more country emission factors are missing.")

    diesel_values = pd.to_numeric(
        factors["Country"], errors="coerce"
    ).dropna()

    if diesel_values.empty:
        raise ValueError("Diesel emission factor was not found.")

    diesel_factor = float(diesel_values.iloc[0])

    if diesel_factor <= 0:
        raise ValueError("Diesel emission factor must be positive.")

    return electricity_factors, diesel_factor



def standardise_site_data(site_data, electricity_factors, diesel_factor):
    """Clean site records and calculate electricity and fuel emissions."""

    df = site_data.copy()

    df["Site_ID"] = df["Site_ID"].astype(str).str.strip().str.upper()
    df["Country"] = df["Country"].astype(str).str.strip()
    df["Electricity_Unit"] = (
        df["Electricity_Unit"].astype(str).str.strip().str.upper()
    )
    df["Month"] = pd.to_datetime(df["Month"], errors="coerce")

    numeric_columns = [
        "Electricity",
        "Diesel_Litres",
        "Pairs_Produced",
        "Hours_Worked",
        "LTI",
        "Near_Misses",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    if df["Month"].isna().any():
        raise ValueError("Site data contains invalid reporting dates.")

    if df[numeric_columns].isna().any().any():
        raise ValueError("Site data contains missing or invalid numeric values.")

    if not df["Electricity_Unit"].isin(["KWH", "MWH"]).all():
        raise ValueError("Unsupported electricity unit found.")

    unknown_countries = sorted(
        set(df["Country"]) - set(electricity_factors)
    )

    if unknown_countries:
        raise ValueError(
            f"Missing electricity emission factors for: {unknown_countries}"
        )

    # Convert all electricity consumption to MWh.
    df["Electricity_MWh"] = df["Electricity"]

    kwh_mask = df["Electricity_Unit"] == "KWH"
    df.loc[kwh_mask, "Electricity_MWh"] = (
        df.loc[kwh_mask, "Electricity"] / 1000
    )

    # Convert MWh to kWh before applying the electricity emission factor.
    df["Electricity_kWh"] = df["Electricity_MWh"] * 1000

    df["Electricity_Emission_Factor"] = df["Country"].map(
        electricity_factors
    )

    df["Electricity_Emissions_kgCO2e"] = (
        df["Electricity_kWh"] * df["Electricity_Emission_Factor"]
    )

    # Diesel emissions use kgCO2e per litre.
    df["Diesel_Emissions_kgCO2e"] = (
        df["Diesel_Litres"] * diesel_factor
    )

    df["Total_Emissions_kgCO2e"] = (
        df["Electricity_Emissions_kgCO2e"]
        + df["Diesel_Emissions_kgCO2e"]
    )

    df["Total_Emissions_tCO2e"] = (
        df["Total_Emissions_kgCO2e"] / 1000
    )

    df["Emissions_Intensity_kgCO2e_per_Pair"] = (
        df["Total_Emissions_kgCO2e"]
        / df["Pairs_Produced"].where(df["Pairs_Produced"] > 0)
    )

    return df.reset_index(drop=True)


def calculate_environmental_kpis(site_data):
    """Calculate January-November environmental and safety KPIs."""

    results = {}

    for year in [2025, 2026]:
        period = site_data[
            (site_data["Month"].dt.year == year)
            & (site_data["Month"].dt.month <= 11)
        ].copy()

        if period.empty:
            raise ValueError(f"No site records found for {year}.")

        total_emissions = period["Total_Emissions_kgCO2e"].sum()
        total_pairs = period["Pairs_Produced"].sum()

        results[year] = {
            "Electricity_MWh": round(
                period["Electricity_MWh"].sum(), 2
            ),
            "Diesel_Litres": int(period["Diesel_Litres"].sum()),
            "Total_Emissions_kgCO2e": round(total_emissions, 2),
            "Total_Emissions_tCO2e": round(total_emissions / 1000, 2),
            "Pairs_Produced": int(total_pairs),
            "Emissions_Intensity_kgCO2e_per_Pair": (
                total_emissions / total_pairs if total_pairs else 0
            ),
            "LTI": int(period["LTI"].sum()),
            "Hours_Worked": int(period["Hours_Worked"].sum()),
            "Near_Misses": int(period["Near_Misses"].sum()),
        }

    kpi_2025 = results[2025]
    kpi_2026 = results[2026]

    intensity_change = (
        (
            kpi_2026["Emissions_Intensity_kgCO2e_per_Pair"]
            / kpi_2025["Emissions_Intensity_kgCO2e_per_Pair"]
        ) - 1
    ) * 100

    ltifr = (
        kpi_2026["LTI"] * 1_000_000 / kpi_2026["Hours_Worked"]
        if kpi_2026["Hours_Worked"] else 0
    )

    return {
        "2025": kpi_2025,
        "2026": kpi_2026,
        "Intensity_Change_Pct": round(intensity_change, 2),
        "LTIFR_2026": round(ltifr, 3),
    }
