from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """Shared state passed between all LangGraph nodes.

    Each agent reads the fields it needs and writes only the field it owns,
    so responsibilities stay separated as the state flows through the graph.
    """

    # Conversation history.
    messages: Annotated[list[BaseMessage], add_messages]

    # Original user question (owned by the caller).
    query: str

    # Research instruction produced by the Coordinator for the Researcher.
    research_task: str

    # Condensed answer produced by the Summarizer.
    summary: str

    # Final response returned to the user.
    final_answer: str

    # Execution status of the workflow.
    status: str
