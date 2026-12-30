from concurrent.futures import ThreadPoolExecutor
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.ai_assistant import (
    AssistantConfigurationError,
    AssistantProviderError,
    generate_assistant_response,
)
from app.services.chart_generator import generate_chart_spec


router = APIRouter(
    prefix="/api/v1/assistant",
    tags=["AI Assistant"],
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=12,
    )
    language: Literal["English", "Kiswahili"] = "English"


class ChatResponse(BaseModel):
    response: str
    model: str
    language: str
    charts: list[dict] = Field(default_factory=list)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        history = [
            item.model_dump()
            for item in request.history
        ]

        with ThreadPoolExecutor(max_workers=2) as executor:
            answer_future = executor.submit(
                generate_assistant_response,
                message=request.message,
                history=history,
                language=request.language,
            )
            chart_future = executor.submit(
                generate_chart_spec,
                message=request.message,
                history=history,
            )
            answer = answer_future.result()
            charts = chart_future.result()

        return ChatResponse(
            response=answer,
            model="nvidia/nemotron-3.5-lightning-30b-a3b",
            language=request.language,
            charts=[charts] if charts else [],
        )

    except AssistantConfigurationError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except AssistantProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc
