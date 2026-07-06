from app.tools.calculator import calculator
from app.tools.search import search_web
from app.tools.webpage import read_webpage

# Central registry of tools available to agents.
TOOLS = [
    search_web,
    read_webpage,
    calculator,
]
