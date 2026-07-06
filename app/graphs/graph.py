from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agents.coordinator import coordinator
from app.agents.researcher import researcher
from app.agents.summarizer import summarizer
from app.graphs.state import AgentState
from app.tools.registry import TOOLS


def build_graph():
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("coordinator", coordinator)
    graph.add_node("researcher", researcher)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_node("summarizer", summarizer)

    # Start
    graph.add_edge(START, "coordinator")

    # Coordinator -> Researcher
    graph.add_edge("coordinator", "researcher")

    # Researcher decides whether to use tools
    graph.add_conditional_edges(
        "researcher",
        tools_condition,
        {
            "tools": "tools",
            END: "summarizer",
        },
    )

    # After tool execution go back to researcher
    graph.add_edge("tools", "researcher")

    # Final step
    graph.add_edge("summarizer", END)

    return graph.compile()


agent_graph = build_graph()
