from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.document_reader import (
    DocumentExtractionError,
    extract_document_text,
)


router = APIRouter(
    prefix="/api/v1/assistant",
    tags=["AI Assistant Attachments"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/attachments")
async def upload_attachment(file: UploadFile = File(...)):
    filename = file.filename or "uploaded-file"

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File is too large. The maximum upload size is 10 MB.",
        )

    try:
        extracted_text = extract_document_text(filename, content)

        return {
            "filename": filename,
            "text": extracted_text,
            "characters": len(extracted_text),
        }

    except DocumentExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()
