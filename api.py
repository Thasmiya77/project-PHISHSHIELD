"""FastAPI routes for PhishShield chat and text analysis."""

import sqlite3
from typing import Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

import backend
from ai import GeminiConfigurationError, GeminiServiceError

app = FastAPI(title="PhishShield API")


class APIRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ChatRequest(APIRequest):
    message: str = Field(min_length=1, max_length=backend.MAX_TEXT_LENGTH)
    conversation_id: UUID | None = None


class AnalysisRequest(APIRequest):
    text: str = Field(min_length=1, max_length=backend.MAX_TEXT_LENGTH)
    conversation_id: UUID | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    sources: list[str]


class AnalysisResponse(BaseModel):
    conversation_id: str
    risk_level: Literal["Low", "Medium", "High", "Unknown"]
    summary: str
    indicators: list[str]
    recommendations: list[str]


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(
    request: Request,
    error: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "detail": (
                "Invalid request. Check required fields, conversation ID format, "
                "and the 10,000-character text limit."
            )
        },
    )


def _database_http_error(error: sqlite3.Error) -> HTTPException:
    is_foreign_key_error = (
        isinstance(error, sqlite3.IntegrityError)
        and "FOREIGN KEY constraint failed" in str(error)
    )
    if is_foreign_key_error:
        return HTTPException(
            status_code=422,
            detail="Conversation ID is invalid or does not exist.",
        )
    return HTTPException(
        status_code=500,
        detail="Database operation failed.",
    )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    conversation_id = (
        str(request.conversation_id)
        if request.conversation_id is not None
        else None
    )

    try:
        if conversation_id is None:
            conversation_id = backend.start_conversation()
        answer, sources = backend.ask_phishshield_with_sources(
            request.message,
            conversation_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except (GeminiConfigurationError, GeminiServiceError) as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except sqlite3.Error as error:
        raise _database_http_error(error) from error

    return ChatResponse(
        conversation_id=conversation_id,
        answer=answer,
        sources=sources,
    )


@app.post("/analyze", response_model=AnalysisResponse)
def analyze(request: AnalysisRequest) -> AnalysisResponse:
    conversation_id = (
        str(request.conversation_id)
        if request.conversation_id is not None
        else None
    )

    try:
        saved_conversation_id, result = backend.analyze_with_history(
            request.text,
            conversation_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except sqlite3.Error as error:
        raise _database_http_error(error) from error

    return AnalysisResponse(
        conversation_id=saved_conversation_id,
        risk_level=result["risk_level"],
        summary=result["summary"],
        indicators=result["indicators"],
        recommendations=result["recommendations"],
    )
