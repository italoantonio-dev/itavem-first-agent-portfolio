# ITAVEM First Agent

A small, consultative agent prototype built with **LangGraph** and **FastAPI**. This repository is an independent portfolio copy of the public `itavem-first-agent-` project, prepared to make its actual scope, architecture, and limitations clear.

> **Status:** experimental, single-turn and consultative. It is not an autonomous agent, production deployment, or business decision system. This copy does not add capabilities or claim production validation.

## What it demonstrates

- A local FastAPI service with `/health`, `/ready`, and `/chat` endpoints.
- A one-node LangGraph workflow that passes one message to a model provider and returns a response.
- A small provider boundary for the OpenAI Responses API, with streamed output and `store=false` in the request payload.
- An injectable token-source interface, keeping credential acquisition separate from the provider.
- Request validation, an input-size limit, and test files using simulated HTTP transport.

## Architecture

```mermaid
flowchart LR
    C[Local client] -->|POST /chat| F[FastAPI]
    F -->|message| G[LangGraph<br/>single respond node]
    G --> P[Responses API provider]
    P --> T[Injected access-token source]
    P -->|HTTPS streaming request<br/>store=false| O[OpenAI Responses API]
    O --> P --> G --> F --> C
    F --> H[/health and /ready]
```

The current app wires a `MissingTokenSource` by default, which returns no token. A real authorization/token source is not integrated. Consequently, `/health` can report that the process is running, while `/ready` reports unavailable and `/chat` cannot complete a live model request until an authorized token source is implemented and supplied.

## Run locally

Requirements: Python 3.14 or newer and [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync
uv run itavem-first-agent
```

The API binds to `127.0.0.1:8010` by default. OpenAPI documentation is available at `http://127.0.0.1:8010/docs`; the health endpoint is `http://127.0.0.1:8010/health`.

No API key or token is included. Do not paste credentials into source code, examples, screenshots, or commits. The current provider interface is not a substitute for a complete authentication flow.

## Technical description

`src/itavem_first_agent/api.py` validates input and exposes the HTTP endpoints. `graph.py` defines a `StateGraph` with a start edge, one `respond` node, and an end edge. The node calls the provider with a fixed system prompt and the request message. `openai_provider.py` obtains a token from the injected token-source interface and consumes the streamed Responses API output. `siwc.py` contains a helper for constructing an authorization attempt with state, nonce, and PKCE values; the complete OAuth callback, token exchange/validation, and secure token storage are not wired into the running application.

## Boundaries and limitations

- One interaction per request; no conversation history or persistent memory.
- No tools, file access, enterprise integrations, or operational actions.
- Consultative output only; responses are not official records or approved decisions.
- No integrated OAuth flow or configured token source in this version. `/ready` returns HTTP 503 with the default token source; live `/chat` therefore requires further authorized implementation.
- Local loopback binding is a development default, not a deployment security guarantee.
- The included tests use simulated transport; this portfolio preparation did not run tests or perform production validation.

## 60-second walkthrough

1. Show the diagram and explain the separation between HTTP API, one-node graph, provider, and injected token source.
2. Open `api.py` and `graph.py` to show the request validation and single `respond` node.
3. Open `openai_provider.py` to show streamed output and `store=false` in the request payload.
4. Start the server and call `/health`; show `/docs` for the API surface.
5. State plainly that `/ready` is unavailable by default because OAuth/token acquisition is not integrated. Do not imply that a live model response or operational action was demonstrated.

## LinkedIn project description

**ITAVEM First Agent** is an experimental, consultative agent prototype built with FastAPI and LangGraph. It exposes a local HTTP API and uses a single-node graph to route a request through a separate Responses API provider. The project keeps token acquisition behind an injected interface, while documenting that the OAuth flow and secure token storage are not integrated in this version. It has no tools, persistent memory, or operational authority.

## LinkedIn post draft

I’ve prepared **ITAVEM First Agent**, a small experiment in structuring an AI agent behind a clear application boundary.

The prototype uses FastAPI for a local HTTP interface and a one-node LangGraph workflow to pass a single request to a separate model-provider component. The provider handles streamed Responses API output, while token acquisition is represented by an injected interface rather than embedded in the graph.

The most important part of documenting this version is being explicit about what it does *not* do: OAuth and secure token storage are not integrated, the default token source is empty, and there are no tools, persistent memory, or operational actions. It is a consultative prototype—not a production-ready agent.

I’m using the project to make the architecture and boundaries reviewable before considering any additional capabilities.

#AppliedAI #AgenticAI #LangGraph #FastAPI #Python #LLM

## Source and portfolio copy

This repository is an independent copy of the public source project at [italoantonio-dev/itavem-first-agent-](https://github.com/italoantonio-dev/itavem-first-agent-). The source repository's internal planning/decision documents were intentionally not copied into this portfolio version.
