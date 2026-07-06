"""Manual end-to-end test of tool routing through the agent graph.

For each query it runs the full workflow and reports which tool(s) the
Researcher decided to call, so you can confirm the conditional routing works.

Run from the project root:

    python scripts/test_tools.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]

from langchain_core.messages import AIMessage  # noqa: E402

from app.graphs.graph import agent_graph  # noqa: E402

TESTS = [
    ("What is (25 * 18) + 44?", "calculator"),
    ("Latest OpenAI announcements", "search_web"),
    ("Summarize https://python.org", "read_webpage"),
    ("Explain recursion.", None),  # None = expect no tool call
]


def tools_called(messages: list) -> list[str]:
    """Return the names of every tool the model requested across the run."""
    names: list[str] = []
    for message in messages:
        if isinstance(message, AIMessage) and message.tool_calls:
            names.extend(call["name"] for call in message.tool_calls)
    return names


def run_test(query: str, expected: str | None) -> bool:
    result = agent_graph.invoke(
        {
            "messages": [],
            "query": query,
            "research_task": "",
            "summary": "",
            "final_answer": "",
            "status": "started",
        }
    )

    called = tools_called(result["messages"])

    if expected is None:
        passed = len(called) == 0
        expectation = "no tool call"
    else:
        passed = expected in called
        expectation = f"{expected}()"

    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {query!r}")
    print(f"        expected : {expectation}")
    print(f"        tools used: {called or 'none'}")
    return passed


def main() -> None:
    results = [run_test(query, expected) for query, expected in TESTS]
    print(f"\n{sum(results)}/{len(results)} tests passed")


if __name__ == "__main__":
    main()
