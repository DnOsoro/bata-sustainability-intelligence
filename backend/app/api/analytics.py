import pandas as pd

from fastapi import APIRouter, HTTPException, Query

from app.config import PROCESSED_DATA_DIR


router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Analytics"],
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


@router.get("/emissions/monthly")
def get_monthly_emissions(
    country: str | None = Query(default=None, min_length=1),
):
    df = load_processed_data("site_environmental.parquet")

    df["Month"] = pd.to_datetime(df["Month"])

    if country and country.strip().casefold() != "all countries":
        df = df[
            df["Country"].astype("string").str.casefold()
            == country.strip().casefold()
        ].copy()

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=f"No emissions data found for {country}.",
        )

    df = df.copy()
    df["Year"] = df["Month"].dt.year
    df["Month_Number"] = df["Month"].dt.month
    df["Month_Name"] = df["Month"].dt.strftime("%b")

    result = (
        df.groupby(
            ["Year", "Month_Number", "Month_Name"],
            as_index=False,
        )
        ["Total_Emissions_kgCO2e"]
        .sum()
        .sort_values(["Year", "Month_Number"])
    )

    result["Total_Emissions_tCO2e"] = (
        result["Total_Emissions_kgCO2e"] / 1000
    )

    return {
        "unit": "tCO2e",
        "period": "January-November",
        "data": result[
            [
                "Year",
                "Month_Number",
                "Month_Name",
                "Total_Emissions_tCO2e",
            ]
        ].round(3).to_dict(orient="records"),
    }


@router.get("/emissions/sites")
def get_site_emissions(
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
            detail=f"No site environmental data found for {year}.",
        )

    result = (
        df.groupby(["Site_ID", "Country"], as_index=False)
        .agg(
            Electricity_MWh=("Electricity_MWh", "sum"),
            Diesel_Litres=("Diesel_Litres", "sum"),
            Pairs_Produced=("Pairs_Produced", "sum"),
            Total_Emissions_kgCO2e=(
                "Total_Emissions_kgCO2e",
                "sum",
            ),
            Total_Emissions_tCO2e=(
                "Total_Emissions_tCO2e",
                "sum",
            ),
            LTI=("LTI", "sum"),
            Hours_Worked=("Hours_Worked", "sum"),
        )
        .sort_values("Site_ID")
    )

    result["Emissions_Intensity_kgCO2e_per_Pair"] = (
        result["Total_Emissions_kgCO2e"]
        / result["Pairs_Produced"]
    )

    return {
        "year": int(year) if year != "all" else "all",
        "unit": "tCO2e",
        "data": result.round(3).to_dict(orient="records"),
    }
