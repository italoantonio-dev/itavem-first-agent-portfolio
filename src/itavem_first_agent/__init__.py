from __future__ import annotations

import uvicorn


def main() -> None:
    """Start the local Tomás Vértice API."""
    uvicorn.run(
        "itavem_first_agent.api:app",
        host="127.0.0.1",
        port=8010,
        reload=False,
        log_level="info",
    )


__all__ = ["main"]
