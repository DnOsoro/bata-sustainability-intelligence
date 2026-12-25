from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.services.msingi_voices import (
    MsingiConfigurationError,
    MsingiProviderError,
    list_voices,
    synthesize_speech,
)


router = APIRouter(
    prefix="/api/v1/voices",
    tags=["MsingiAI Voices"],
)


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    voice_id: str = Field(min_length=1, max_length=100)


@router.get("")
def get_voices():
    try:
        voices = list_voices()

        return {
            "voices": voices,
            "count": len(voices),
        }

    except MsingiConfigurationError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except MsingiProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc


@router.post("/speech")
def generate_speech(request: SpeechRequest):
    try:
        audio = synthesize_speech(
            text=request.text,
            voice_id=request.voice_id,
        )

        return Response(
            content=audio,
            media_type="audio/wav",
            headers={
                "Content-Disposition": 'inline; filename="speech.wav"',
            },
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except MsingiConfigurationError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except MsingiProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc
