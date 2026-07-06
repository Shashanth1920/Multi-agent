from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.graphs.state import AgentState
from app.services.llm import llm
from app.tools.registry import TOOLS
from app.utils.prompt_loader import load_prompt

SYSTEM_PROMPT = load_prompt("researcher.txt")

# Bind tools to the model once
llm_with_tools = llm.bind_tools(TOOLS)


def researcher(state: AgentState) -> AgentState:
    """
    Research agent capable of calling tools.
    """

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=state["research_task"]),
        *state["messages"],
    ]

    response: AIMessage = llm_with_tools.invoke(messages)

    return {
        **state,
        "messages": [response],
        "status": "researching",
    }
