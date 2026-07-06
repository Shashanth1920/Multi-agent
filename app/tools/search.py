from langchain_core.tools import tool
from tavily import TavilyClient

from app.core.config import get_settings

settings = get_settings()

client = TavilyClient(api_key=settings.tavily_api_key)


@tool
def search_web(query: str) -> str:
    """
    Search the web for up-to-date information.

    Use this tool whenever the user asks about:
    - recent events
    - current news
    - people
    - companies
    - technologies
    - anything requiring up-to-date knowledge

    Args:
        query: Search query.

    Returns:
        Search results as formatted text.
    """

    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=5,
    )

    results = response.get("results", [])

    if not results:
        return "No relevant search results found."

    output = []

    for i, result in enumerate(results, start=1):
        output.append(f"""
Result {i}

Title:
{result.get("title")}

URL:
{result.get("url")}

Content:
{result.get("content")}
""")

    return "\n".join(output)
