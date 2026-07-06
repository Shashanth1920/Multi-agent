from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.graphs.state import AgentState
from app.services.llm import llm
from app.utils.prompt_loader import load_prompt

SYSTEM_PROMPT = load_prompt("summarizer.txt")


def summarizer(state: AgentState) -> AgentState:
    """
    Convert the researcher's output into the final response.
    """

    # Get the last AI response from the research workflow
    last_ai_message = ""

    for message in reversed(state["messages"]):
        if isinstance(message, AIMessage):
            last_ai_message = message.content
            break

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=last_ai_message),
    ]

    response = llm.invoke(messages)

    return {
        **state,
        "summary": response.content,
        "final_answer": response.content,
        "status": "completed",
    }
