"""Load agent system prompts stored as plain-text files in this package.

Keeping prompts in ``.txt`` files (instead of hardcoded Python strings) makes
them easy to iterate on and diff in version control.

Usage::

    from app.prompts import load_prompt

    system = load_prompt("coordinator")
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

_PROMPTS_DIR = Path(__file__).parent


@lru_cache
def load_prompt(name: str) -> str:
    """Return the text of ``<name>.txt`` from this package.

    The result is cached, so each prompt file is read from disk only once.

    Raises:
        FileNotFoundError: if no prompt file matches ``name``.
    """
    path = _PROMPTS_DIR / f"{name}.txt"
    if not path.is_file():
        available = ", ".join(sorted(p.stem for p in _PROMPTS_DIR.glob("*.txt")))
        raise FileNotFoundError(
            f"No prompt named {name!r} in {_PROMPTS_DIR}. Available: {available}"
        )
    return path.read_text(encoding="utf-8").strip()


__all__ = ["load_prompt"]
