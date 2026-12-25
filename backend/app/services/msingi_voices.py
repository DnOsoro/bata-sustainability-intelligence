import os

import httpx
from dotenv import load_dotenv

from app.config import PROJECT_ROOT


load_dotenv(PROJECT_ROOT / "backend" / ".env")

MSINGI_BASE_URL = os.getenv(
    "MSINGI_BASE_URL",
    "https://api.msingiai.com",
).rstrip("/")


class MsingiConfigurationError(Exception):
    """Raised when MsingiAI credentials are unavailable."""


class MsingiProviderError(Exception):
    """Raised when the MsingiAI API request fails."""


def list_voices() -> list[dict]:
    api_key = os.getenv("MSINGI_API_KEY")

    if not api_key:
        raise MsingiConfigurationError(
            "MsingiAI API key is not configured."
        )

    try:
        response = httpx.get(
            f"{MSINGI_BASE_URL}/v1/voices",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
            timeout=30.0,
        )

        response.raise_for_status()
        payload = response.json()

    except httpx.HTTPStatusError as exc:
        raise MsingiProviderError(
            f"MsingiAI rejected the voice catalogue request "
            f"(HTTP {exc.response.status_code})."
        ) from exc

    except (httpx.HTTPError, ValueError) as exc:
        raise MsingiProviderError(
            "Unable to retrieve the MsingiAI voice catalogue."
        ) from exc

    voices = payload.get("voices") if isinstance(payload, dict) else None

    if not isinstance(voices, list):
        raise MsingiProviderError(
            "MsingiAI returned an unexpected voice catalogue format."
        )

    return [
        voice
        for voice in voices
        if isinstance(voice, dict)
    ]
def synthesize_speech(text: str, voice_id: str) -> bytes:
    """Generate speech audio using MsingiAI TTS."""

    api_key = os.getenv("MSINGI_API_KEY")

    if not api_key:
        raise MsingiConfigurationError(
            "MsingiAI API key is not configured."
        )

    if not text.strip():
        raise ValueError("Speech text cannot be empty.")

    if len(text) > 2000:
        raise ValueError(
            "Speech text cannot exceed 2,000 characters."
        )

    if not voice_id.strip():
        raise ValueError("A voice must be selected.")

    try:
        response = httpx.post(
            f"{MSINGI_BASE_URL}/v1/audio/speech",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "audio/wav",
                "Content-Type": "application/json",
            },
            json={
                "text": text,
                "voice_id": voice_id,
            },
            timeout=90.0,
        )

        response.raise_for_status()

    except httpx.HTTPStatusError as exc:
        raise MsingiProviderError(
            "MsingiAI speech generation failed "
            f"(HTTP {exc.response.status_code})."
        ) from exc

    except httpx.HTTPError as exc:
        raise MsingiProviderError(
            "Unable to connect to MsingiAI speech service."
        ) from exc

    content_type = response.headers.get(
        "content-type", ""
    ).lower()

    if not (
        content_type.startswith("audio/wav")
        or content_type.startswith("audio/x-wav")
    ):
        raise MsingiProviderError(
            "MsingiAI returned an unexpected audio format."
        )

    if not response.content:
        raise MsingiProviderError(
            "MsingiAI returned empty audio."
        )

    return response.content
