import os
from pathlib import Path

# Project directories
BACKEND_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_ROOT.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"

# Local development uses the repository-level processed data.
# Vercel uses the processed data packaged inside the backend service.
if os.getenv("VERCEL"):
    PROCESSED_DATA_DIR = BACKEND_ROOT / "data" / "processed"
else:
    PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Source workbook
SOURCE_WORKBOOK = RAW_DATA_DIR / "bata_sustainability_training.xlsx"

# Reporting configuration
REPORTING_START_YEAR = 2025
REPORTING_YEAR = 2026
REPORTING_START_MONTH = 1
REPORTING_END_MONTH = 11

# Expected source worksheets
SOURCE_SHEETS = {
    "suppliers": "Suppliers",
    "firm_a_audits": "Audits_FirmA",
    "firm_b_audits": "Audits_FirmB",
    "late_batch": "Late_Batch",
    "caps": "CAPs",
    "site_monthly": "Site_Monthly",
    "emission_factors": "Emission_Factors",
}


def validate_project_paths():
    required_paths = [
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        SOURCE_WORKBOOK,
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(f"Required path not found: {path}")


if __name__ == "__main__":
    validate_project_paths()
    print("Project configuration loaded successfully.")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Source workbook: {SOURCE_WORKBOOK}")
    print(f"Processed data directory: {PROCESSED_DATA_DIR}")
