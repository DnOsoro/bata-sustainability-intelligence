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


def _parse_pcm_headers(headers: httpx.Headers) -> int:
    """Validate MsingiAI's PCM response and return its sample rate."""

    content_type = headers.get("content-type", "").lower()
    parts = [
        part.strip()
        for part in content_type.split(";")
    ]
    media_type = parts[0] if parts else ""

    if media_type not in ("audio/pcm", "application/octet-stream"):
        raise MsingiProviderError(
            f"MsingiAI returned an unsupported streaming format: {media_type or 'unknown'}."
        )

    parameters = {}

    for part in parts[1:]:
        if "=" in part:
            key, value = part.split("=", 1)
            parameters[key.strip()] = value.strip().strip('"')

    channels = headers.get(
        "x-channels",
        parameters.get("channels", "1"),
    )

    encoding = headers.get(
        "x-audio-format",
        parameters.get("format", parameters.get("encoding", "s16le")),
    ).lower()

    if channels != "1":
        raise MsingiProviderError(
            "MsingiAI returned unsupported PCM audio. Mono audio is required."
        )

    if encoding not in ("s16le", "pcm_s16le"):
        raise MsingiProviderError(
            f"MsingiAI returned unsupported PCM encoding: {encoding}."
        )

    try:
        sample_rate = int(
            headers.get(
                "x-sample-rate",
                parameters.get("rate", "48000"),
            )
        )
    except (TypeError, ValueError) as exc:
        raise MsingiProviderError(
            "MsingiAI returned an invalid PCM sample rate."
        ) from exc

    if not 8000 <= sample_rate <= 192000:
        raise MsingiProviderError(
            "MsingiAI returned an unsupported PCM sample rate."
        )

    return sample_rate


async def open_speech_stream(
    text: str,
    voice_id: str,
) -> tuple[httpx.AsyncClient, httpx.Response, int]:
    """Open an authenticated MsingiAI PCM streaming response."""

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

    client = httpx.AsyncClient(
        timeout=httpx.Timeout(90.0, connect=4.0),
        limits=httpx.Limits(
            max_keepalive_connections=10,
            max_connections=20,
            keepalive_expiry=30.0,
        ),
    )

    try:
        request = client.build_request(
            "POST",
            f"{MSINGI_BASE_URL}/v1/audio/speech/stream",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "audio/pcm",
                "Content-Type": "application/json",
            },
            json={
                "text": text,
                "voice_id": voice_id,
            },
        )

        upstream = await client.send(request, stream=True)

        if upstream.status_code >= 400:
            status_code = upstream.status_code
            await upstream.aread()
            await upstream.aclose()

            raise MsingiProviderError(
                f"MsingiAI speech streaming failed (HTTP {status_code})."
            )

        sample_rate = _parse_pcm_headers(upstream.headers)

        return client, upstream, sample_rate

    except Exception:
        await client.aclose()
        raise
