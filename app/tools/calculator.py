import math

from langchain_core.tools import tool

SAFE_GLOBALS = {
    "__builtins__": {},
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "pow": pow,
    "sum": sum,
    "math": math,
}


@tool
def calculator(expression: str) -> str:
    """
    Safely evaluate a mathematical expression.

    Use this tool for EVERY arithmetic or mathematical calculation, even simple
    ones. Do not compute math yourself — always call this tool so the result is
    verified.

    Examples:
    - 25 * 18
    - (2500 * 12) / 100
    - math.sqrt(144)
    - math.sin(math.pi / 2)
    """

    try:
        result = eval(expression, SAFE_GLOBALS, {})
        return str(result)

    except Exception as e:
        return f"Calculation Error: {e}"
