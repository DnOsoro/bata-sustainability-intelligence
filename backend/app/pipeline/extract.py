import pandas as pd
from loguru import logger

from app.config import SOURCE_WORKBOOK, SOURCE_SHEETS, validate_project_paths


def load_source_workbook():
    """Load the original assessment input sheets into pandas DataFrames."""

    validate_project_paths()

    logger.info("Starting workbook extraction")

    datasets = {}

    for dataset_name, sheet_name in SOURCE_SHEETS.items():
        try:
            df = pd.read_excel(
                SOURCE_WORKBOOK,
                sheet_name=sheet_name,
                engine="openpyxl",
            )

            # Remove completely empty rows and columns.
            df = df.dropna(how="all").dropna(axis=1, how="all")

            datasets[dataset_name] = df

            logger.success(
                "{} loaded: {} rows, {} columns",
                sheet_name,
                len(df),
                len(df.columns),
            )

        except Exception as exc:
            logger.exception("Failed to load worksheet: {}", sheet_name)
            raise RuntimeError(
                f"Could not extract worksheet '{sheet_name}'"
            ) from exc

    logger.success("Workbook extraction completed")

    return datasets


if __name__ == "__main__":
    datasets = load_source_workbook()

    print("\nEXTRACTION SUMMARY")
    print("-" * 45)

    for name, df in datasets.items():
        print(f"{name:<20} {len(df):>6} records")
