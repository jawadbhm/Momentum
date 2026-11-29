"""Public Cloud Run API for the Next.js demo."""

import asyncio
import json
import os
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import aclosing, asynccontextmanager, suppress
from typing import Annotated

from fastapi import FastAPI, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from starlette.exceptions import HTTPException

from .agent import MODEL_ID, build_workflow, root_agent
from .runtime import Packet, RunError, WorkflowRuntime
from .schemas import AnalyzeRequest, ClarificationAnswers
from .telemetry import RunTrace

HEADERS = {"Cache-Control": "no-store, no-transform", "X-Accel-Buffering": "no"}
RunId = Annotated[str, Path(pattern="^[0-9a-f]{32}$")]


def stream_response(packets: AsyncGenerator[Packet]) -> StreamingResponse:
    async def frames() -> AsyncIterator[str]:
        async with aclosing(packets):
            async for kind, data in packets:
                payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
                yield f"event: {kind}\ndata: {payload}\n\n"

    return StreamingResponse(frames(), media_type="text/event-stream", headers=HEADERS)


def create_app(
    runtime: WorkflowRuntime | None = None, *, model_id: str = MODEL_ID, origins: list[str] | None = None
) -> FastAPI:
    if runtime is None:
        workflow = root_agent if model_id == MODEL_ID else build_workflow(model_id)
        runtime = WorkflowRuntime(
            workflow, model_id, starts_per_minute=int(os.getenv("MOMENTUM_STARTS_PER_MINUTE", "45"))
        )
    workflow_runtime = runtime

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        async def sweep() -> None:
            while True:
                await asyncio.sleep(30)
                await workflow_runtime.expire()

        sweeper = asyncio.create_task(sweep())
        try:
            yield
        finally:
            sweeper.cancel()
            with suppress(asyncio.CancelledError):
                await sweeper
            await workflow_runtime.runner.close()

    api = FastAPI(
        title="Momentum", version="2.0.0", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
    )
    allow = (
        origins
        if origins is not None
        else os.getenv("MOMENTUM_WEB_ORIGINS", "http://localhost:3000").split(",")
    )
    api.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip().rstrip("/") for origin in allow if origin.strip()],
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @api.exception_handler(RunError)
    async def run_error(_request: Request, exc: RunError) -> JSONResponse:
        trace = exc.run.trace if exc.run else RunTrace(workflow_runtime.model_id)
        return JSONResponse(
            {
                "run_id": exc.run.id if exc.run else None,
                "code": exc.code,
                "message": str(exc),
                "trace": trace.snapshot().model_dump(mode="json"),
            },
            status_code=exc.status,
            headers=HEADERS | ({"Retry-After": "60"} if exc.status == 429 else {}),
        )

    @api.exception_handler(RequestValidationError)
    async def input_error(request: Request, _exc: RequestValidationError) -> JSONResponse:
        return await run_error(
            request, RunError(422, "invalid_request", "Check the request text or answers.")
        )

    @api.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        return await run_error(request, RunError(exc.status_code, "http_error", str(exc.detail)))

    @api.get("/healthz")
    async def health() -> JSONResponse:
        return JSONResponse(
            {"status": "ok", "trace": RunTrace(workflow_runtime.model_id).snapshot().model_dump(mode="json")},
            headers=HEADERS,
        )

    @api.post("/analyze")
    async def analyze(payload: AnalyzeRequest) -> StreamingResponse:
        run = await workflow_runtime.start()
        return stream_response(workflow_runtime.stream(run, request_text=payload.request))

    @api.post("/runs/{run_id}/answers")
    async def resume(run_id: RunId, payload: ClarificationAnswers) -> StreamingResponse:
        run = await workflow_runtime.resume(run_id, payload.answers)
        return stream_response(workflow_runtime.stream(run, answers=payload.answers))

    return api


app = create_app()
