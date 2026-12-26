import httpx

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from app.services.msingi_voices import (
    MsingiConfigurationError,
    MsingiProviderError,
    list_voices,
    open_speech_stream,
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


@router.post("/speech/stream")
async def generate_speech_stream(request: SpeechRequest):
    """Stream mono PCM16 audio from MsingiAI."""

    try:
        client, upstream, sample_rate = await open_speech_stream(
            text=request.text,
            voice_id=request.voice_id,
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

    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to MsingiAI speech streaming service.",
        ) from exc

    async def pcm_body():
        try:
            async for chunk in upstream.aiter_bytes(chunk_size=4096):
                if chunk:
                    yield chunk
        finally:
            await upstream.aclose()
            await client.aclose()

    return StreamingResponse(
        pcm_body(),
        media_type="audio/pcm",
        headers={
            "Cache-Control": "no-store",
            "X-Accel-Buffering": "no",
            "X-Sample-Rate": str(sample_rate),
            "X-Audio-Format": "s16le",
            "X-Channels": "1",
        },
    )
