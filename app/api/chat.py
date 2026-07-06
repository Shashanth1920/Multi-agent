from fastapi import APIRouter
from langchain_core.messages import AIMessage
from pydantic import BaseModel

from app.graphs.graph import agent_graph
from app.graphs.state import AgentState

router = APIRouter()


class ChatRequest(BaseModel):
    """Incoming chat question."""

    message: str


class ToolUsage(BaseModel):
    """A tool the Researcher invoked, with how many times it was called."""

    name: str
    count: int


class ChatResponse(BaseModel):
    """The final answer plus which tools (if any) were used to produce it."""

    response: str
    tools_used: list[ToolUsage]


def _collect_tools_used(messages: list) -> list[ToolUsage]:
    """Count each tool requested across the run, in first-seen order.

    Tool calls are recorded on the Researcher's ``AIMessage`` outputs, so we
    walk the message history and tally every ``tool_calls`` entry.
    """
    counts: dict[str, int] = {}
    for message in messages:
        if isinstance(message, AIMessage) and message.tool_calls:
            for call in message.tool_calls:
                name = call["name"]
                counts[name] = counts.get(name, 0) + 1

    return [ToolUsage(name=name, count=count) for name, count in counts.items()]


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Run the multi-agent workflow and return the answer and tools used."""

    initial_state: AgentState = {
        "messages": [],
        "query": request.message,
        "research_task": "",
        "summary": "",
        "final_answer": "",
        "status": "started",
    }

    result = agent_graph.invoke(initial_state)

    return ChatResponse(
        response=result["final_answer"],
        tools_used=_collect_tools_used(result["messages"]),
    )
