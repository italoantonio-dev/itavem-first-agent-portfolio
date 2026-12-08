from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .config import Settings
from .graph import build_graph
from .openai_provider import OpenAIResponsesProvider, AccessTokenSource

logger = logging.getLogger("itavem_first_agent")


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1, max_length=32000)

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("A mensagem não pode estar vazia.")
        return value


class ChatResponse(BaseModel):
    agent: str
    mode: str
    model: str
    response: str


class MissingTokenSource:
    async def get_access_token(self) -> str:
        return ""


def create_app(
    settings: Settings | None = None,
    model_provider: OpenAIResponsesProvider | None = None,
    token_source: AccessTokenSource | None = None,
) -> FastAPI:
    settings = settings or Settings.from_env()
    provider = model_provider or OpenAIResponsesProvider(token_source or MissingTokenSource())
    graph = build_graph(provider, settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        close = getattr(provider, "aclose", None)
        if close is not None:
            await close()

    app = FastAPI(
        title="ITAVEM | Tomás Vértice",
        description="API local experimental do Chief of Staff da ITAVEM.",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.model_provider = provider
    app.state.agent_graph = graph

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "agent": "Tomas Vertice", "mode": "consultivo"}

    @app.get("/ready", tags=["health"])
    async def readiness() -> dict[str, str]:
        if not await provider.is_ready():
            raise HTTPException(status_code=503, detail="Autorização Sign in with ChatGPT ausente.")
        return {"status": "ready", "model": settings.openai_model}

    @app.post("/chat", response_model=ChatResponse, tags=["conversation"])
    async def chat(request: ChatRequest) -> ChatResponse:
        if len(request.message) > settings.max_input_chars:
            raise HTTPException(
                status_code=422,
                detail=f"A mensagem excede o limite de {settings.max_input_chars} caracteres.",
            )
        try:
            result = await graph.ainvoke({"message": request.message})
        except Exception as exc:
            logger.exception("Falha ao processar mensagem com o agente.")
            raise HTTPException(
                status_code=502,
                detail="Não foi possível obter resposta do modelo ChatGPT.",
            ) from exc
        return ChatResponse(
            agent="Tomás Vértice",
            mode="consultivo",
            model=settings.openai_model,
            response=result["response"],
        )

    return app


app = create_app()
