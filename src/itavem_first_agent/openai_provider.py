from __future__ import annotations

import json
from typing import Protocol

import httpx


class AccessTokenSource(Protocol):
    async def get_access_token(self) -> str: ...


class OpenAIResponsesProvider:
    """Minimal SIWC-compatible Responses API client with injected token source."""

    def __init__(
        self,
        token_source: AccessTokenSource,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._token_source = token_source
        self._client = client or httpx.AsyncClient(
            timeout=httpx.Timeout(90.0, connect=10.0),
        )
        self._owns_client = client is None

    async def is_ready(self) -> bool:
        try:
            return bool(await self._token_source.get_access_token())
        except Exception:
            return False

    async def respond(self, *, model: str, instructions: str, message: str) -> str:
        token = await self._token_source.get_access_token()
        if not token:
            raise RuntimeError("Autorização ChatGPT ausente.")

        payload = {
            "model": model,
            "instructions": instructions,
            "input": message,
            "stream": True,
            "store": False,
        }
        response_text: list[str] = []
        completed = False
        async with self._client.stream(
            "POST",
            "https://api.openai.com/v1/responses",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
        ) as response:
            response.raise_for_status()
            event_type = ""
            async for line in response.aiter_lines():
                if line.startswith("event:"):
                    event_type = line[6:].strip()
                    continue
                if not line.startswith("data:"):
                    continue
                raw_data = line[5:].strip()
                if raw_data == "[DONE]":
                    completed = True
                    continue
                try:
                    event = json.loads(raw_data)
                except json.JSONDecodeError as exc:
                    raise RuntimeError("Evento SSE inválido recebido da Responses API.") from exc
                kind = event.get("type", event_type)
                if kind == "response.output_text.delta":
                    delta = event.get("delta")
                    if isinstance(delta, str):
                        response_text.append(delta)
                elif kind == "response.completed":
                    completed = True
                elif kind == "response.failed":
                    raise RuntimeError("A Responses API informou falha na geração.")
                elif kind == "error":
                    raise RuntimeError("A Responses API retornou um erro no stream.")
        if not completed:
            raise RuntimeError("Stream da Responses API terminou sem evento completion.")
        return "".join(response_text)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()
