import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import PROCESSED_DATA_DIR
from app.api.analytics import router as analytics_router
from app.api.operations import router as operations_router
from app.api.assistant import router as assistant_router
from app.api.attachments import router as attachments_router
from app.api.voices import router as voices_router

app = FastAPI(
    title="Bata Sustainability Intelligence API",
    description="Validated sustainability analytics API.",
    version="1.0.0",
)

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000").rstrip("/")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        frontend_url,
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Accept", "Content-Type"],
)


@app.get("/health", tags=["Health"])
def health_check():
    summary_path = PROCESSED_DATA_DIR / "kpi_summary.json"

    return {
        "status": "healthy",
        "service": "Bata Sustainability Intelligence API",
        "pipeline_summary_available": summary_path.is_file(),
    }


@app.get("/api/v1/dashboard", tags=["Dashboard"])
def get_dashboard_summary():
    summary_path = PROCESSED_DATA_DIR / "kpi_summary.json"

    if not summary_path.is_file():
        raise HTTPException(
            status_code=503,
            detail="KPI summary is unavailable. Run the data pipeline first.",
        )

    try:
        with summary_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        raise HTTPException(
            status_code=500,
            detail="Unable to read the KPI summary.",
        )


app.include_router(analytics_router)

app.include_router(operations_router)

app.include_router(assistant_router)

app.include_router(attachments_router)

app.include_router(voices_router)
