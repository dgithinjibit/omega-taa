"""HTTP API for the OpenCog Hyperon/MeTTa classroom Education Unit."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend.ai_curriculum import UnknownCurriculumStep
from backend.open_cog_education import (
    EducationUnit,
    Event,
    Grounder,
    GroundingError,
    LessonConfig,
    NoActiveLesson,
    PauseRequest,
    PolicyExecutionError,
    UnitPaused,
    UnknownStudent,
    ground_intent_with_groq,
)

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)


async def require_api_token(
    request: Request,
    authorization: str | None = Header(default=None),
) -> None:
    expected_token: str = request.app.state.api_token
    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="EDUCATION_API_TOKEN is not configured.",
        )
    scheme, separator, supplied_token = (authorization or "").partition(" ")
    if (
        not separator
        or scheme.lower() != "bearer"
        or not secrets.compare_digest(supplied_token, expected_token)
    ):
        raise HTTPException(
            status_code=401,
            detail="A valid bearer token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def create_app(
    *,
    api_token: str | None = None,
    cors_origins: tuple[str, ...] | None = None,
    allowed_hosts: tuple[str, ...] | None = None,
    grounder: Grounder | None = None,
) -> FastAPI:
    application = FastAPI(
        title="Codey Education Unit",
        version="0.4.0",
        description="A teacher-controlled OpenCog Hyperon/MeTTa education runtime.",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    configured_api_token = (
        api_token if api_token is not None else os.getenv("EDUCATION_API_TOKEN", "")
    ).strip()
    origins = cors_origins or tuple(
        origin.strip()
        for origin in os.getenv(
            "EDUCATION_CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    )
    hosts = allowed_hosts or tuple(
        host.strip()
        for host in os.getenv(
            "EDUCATION_ALLOWED_HOSTS",
            "localhost,127.0.0.1,host.docker.internal,testserver",
        ).split(",")
        if host.strip()
    )
    if "*" in origins:
        raise ValueError("EDUCATION_CORS_ORIGINS must not contain a wildcard.")
    if not hosts:
        raise ValueError("EDUCATION_ALLOWED_HOSTS must contain at least one host.")

    application.state.education = EducationUnit(
        grounder=grounder if grounder is not None else ground_intent_with_groq
    )
    application.state.api_token = configured_api_token

    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(origins),
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
        allow_credentials=False,
    )
    application.add_middleware(TrustedHostMiddleware, allowed_hosts=list(hosts))

    @application.get("/api/health")
    async def health(
        _: None = Depends(require_api_token),
    ) -> dict[str, str | bool | None]:
        education: EducationUnit = application.state.education
        return {
            "status": "ok" if education.runtime_ready else "degraded",
            "service": "codey-education-unit",
            "runtime": "OpenCog Hyperon/MeTTa",
            "runtime_ready": education.runtime_ready,
            "lesson_active": education.lesson is not None,
            "paused": education.paused,
        }

    @application.post("/api/lesson", response_model=LessonConfig)
    async def start_lesson(
        config: LessonConfig,
        _: None = Depends(require_api_token),
    ) -> LessonConfig:
        education: EducationUnit = application.state.education
        try:
            return await education.start_lesson(config)
        except UnknownCurriculumStep as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @application.post("/api/events")
    async def tutor(
        event: Event,
        _: None = Depends(require_api_token),
    ) -> dict[str, object]:
        education: EducationUnit = application.state.education
        try:
            turn = await education.tutor(event)
        except NoActiveLesson as error:
            raise HTTPException(status_code=409, detail=str(error)) from error
        except UnknownStudent as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except UnitPaused as error:
            raise HTTPException(status_code=409, detail=str(error)) from error
        except PolicyExecutionError as error:
            raise HTTPException(status_code=502, detail=str(error)) from error
        except GroundingError as error:
            raise HTTPException(status_code=502, detail=str(error)) from error
        return turn.model_dump(mode="json")

    @application.get("/api/feed")
    async def feed(
        _: None = Depends(require_api_token),
    ) -> list[dict[str, object]]:
        education: EducationUnit = application.state.education
        return [episode.model_dump(mode="json") for episode in education.feed]

    @application.post("/api/pause")
    async def set_pause(
        request: PauseRequest,
        _: None = Depends(require_api_token),
    ) -> dict[str, bool]:
        education: EducationUnit = application.state.education
        education.set_paused(request.paused)
        return {"paused": education.paused}

    @application.post("/api/end-session")
    async def end_session(
        _: None = Depends(require_api_token),
    ) -> dict[str, bool]:
        education: EducationUnit = application.state.education
        await education.end_lesson()
        return {"ended": True}

    return application


app = create_app()
