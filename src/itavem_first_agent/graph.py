from __future__ import annotations
from typing import NotRequired, TypedDict
from langgraph.graph import END, START, StateGraph
from .config import Settings
from .identity import TOMAS_SYSTEM_PROMPT

class AgentState(TypedDict):
    message: str
    response: NotRequired[str]

def build_graph(model_provider, settings: Settings):
    """Build a one-turn consultative graph without tools or persistence."""
    async def respond(state: AgentState) -> dict[str, str]:
        text = await model_provider.respond(
            model=settings.openai_model,
            instructions=TOMAS_SYSTEM_PROMPT,
            message=state["message"],
        )
        return {"response": text}
    workflow = StateGraph(AgentState)
    workflow.add_node("respond", respond)
    workflow.add_edge(START, "respond")
    workflow.add_edge("respond", END)
    return workflow.compile()
