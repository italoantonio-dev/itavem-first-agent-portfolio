from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    openai_model: str = "gpt-5.1"
    max_input_chars: int = 8000

    @classmethod
    def from_env(cls) -> "Settings":
        max_input_chars = int(os.getenv("AGENT_MAX_INPUT_CHARS", "8000"))
        if not 1 <= max_input_chars <= 32000:
            raise ValueError("AGENT_MAX_INPUT_CHARS deve estar entre 1 e 32000.")
        return cls(
            openai_model=os.getenv("OPENAI_MODEL", "gpt-5.1"),
            max_input_chars=max_input_chars,
        )
