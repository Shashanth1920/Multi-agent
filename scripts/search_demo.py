import sys
from pathlib import Path

# Make `import app...` work when run as `python scripts/search_demo.py`,
# and print UTF-8 so results don't crash the Windows console.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
from app.tools.calculator import calculator  # noqa: E402  (after sys.path setup)

print(calculator.invoke({"expression": "25 * 18"}))

print(calculator.invoke({"expression": "(5000*18)/100"}))

print(calculator.invoke({"expression": "math.sqrt(256)"}))
