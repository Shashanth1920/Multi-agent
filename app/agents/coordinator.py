from langchain_core.messages import HumanMessage, SystemMessage

from app.graphs.state import AgentState
from app.services.llm import llm
from app.utils.prompt_loader import load_prompt

SYSTEM_PROMPT = load_prompt("coordinator.txt")


def coordinator(state: AgentState) -> AgentState:
    """
    Creates a research task from the user's request.
    """

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=state["query"]),
    ]

    response = llm.invoke(messages)

    return {
        **state,
        "research_task": response.content,
        "status": "coordinator_completed",
    }
