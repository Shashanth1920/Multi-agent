import trafilatura
from langchain_core.tools import tool


@tool
def read_webpage(url: str) -> str:
    """
    Extract the main textual content from a webpage.

    Use this tool after search results when you need
    more detailed information from a specific page.

    Args:
        url: URL of the webpage.

    Returns:
        Clean extracted text.
    """

    downloaded = trafilatura.fetch_url(url)

    if downloaded is None:
        return "Failed to download webpage."

    extracted = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=True,
        include_links=False,
    )

    if not extracted:
        return "No readable content found."

    # Prevent extremely long context
    return extracted[:8000]
