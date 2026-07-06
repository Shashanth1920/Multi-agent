# 🤖 Multi-Agent AI

A multi-agent orchestration service built on **LangGraph**, **LangChain**, and **FastAPI**, with a built-in web interface that shows you *which tools* each answer used.

Ask a question and three specialist agents collaborate to answer it:

1. **Coordinator** turns your request into a focused research task.
2. **Researcher** gathers the information, calling tools (web search, webpage reader, calculator) when it needs them.
3. **Summarizer** distills everything into a clean final answer.

The web UI renders the answer as Markdown and displays a badge showing exactly which tools were used — or tells you when the model answered on its own.

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Screenshots / Demo](#screenshots--demo)
- [Installation](#installation)
- [Usage](#usage)
- [Example Requests](#example-requests)
- [Project Structure](#project-structure)
- [Tools](#tools)
- [Development](#development)
- [Testing](#testing)
- [Run with Docker](#run-with-docker)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## Overview

This project demonstrates a **production-style multi-agent architecture** where responsibilities are cleanly separated and the flow is orchestrated by a graph rather than ad-hoc function calls:

- Each agent owns exactly one field of shared state (no overwriting each other's work).
- The Researcher can call tools in a **ReAct loop** — decide, call a tool, read the result, decide again.
- A FastAPI backend serves both a JSON API (`/chat`) and a lightweight web interface.
- Every answer reports its **tool usage** for full transparency.

---

## Architecture

```
                                User
                                  │
                                  ▼
                             FastAPI  (app/main.py, /chat)
                                  │
                                  ▼
                            LangGraph  (app/graphs/graph.py)
                                  │
                                  ▼
                             Coordinator          → writes research_task
                                  │
                                  ▼
                            Research Agent         ← ReAct loop
                                  │
              ┌───────────────────┼────────────────────┐
              ▼                   ▼                     ▼
         search_web         read_webpage           calculator
              │                   │                     │
              └───────────────────┼─────────────────────┘
                                  │  (tool results loop back to the Researcher)
                                  ▼
                            Summary Agent          → writes summary / final_answer
                                  │
                                  ▼
                            Final Response  +  tools used
```

**Graph flow (LangGraph):**

```
START → coordinator → researcher ──(tools_condition)──┐
                          ▲                            │
                          │  tool result               ├─ tool_calls → tools → (loop back)
                          └────────────────────────────┘
                                                        └─ no tool_calls → summarizer → END
```

**Shared state** (`app/graphs/state.py`) — each field is written by exactly one agent:

| Field           | Written by  | Purpose                              |
| --------------- | ----------- | ------------------------------------ |
| `query`         | caller      | The user's original question         |
| `research_task` | Coordinator | Instruction for the Researcher       |
| `messages`      | Researcher  | Tool calls + results (ReAct history) |
| `summary`       | Summarizer  | Condensed answer                     |
| `final_answer`  | Summarizer  | The response returned to the user    |
| `status`        | all         | Current workflow stage               |

---

## Tech Stack

| Layer            | Technology                                        |
| ---------------- | ------------------------------------------------- |
| Orchestration    | **LangGraph** (stateful multi-agent graph)        |
| LLM framework    | **LangChain** + **OpenAI** (`gpt-4o-mini` default)|
| Web framework    | **FastAPI** + **Uvicorn**                         |
| Web search       | **Tavily**                                        |
| Content extraction | **Trafilatura**                                 |
| Config / validation | **python-dotenv**, **Pydantic**                |
| Frontend         | Vanilla **HTML / CSS / JS** + **Marked** (Markdown)|
| Tooling          | **pytest**, **black**, **ruff**                   |
| Packaging        | **Docker** / **docker-compose**                   |

---

## Screenshots / Demo

> Add a screenshot and a short demo GIF here — they make a big difference on GitHub.

![Web interface](docs/screenshot.png)

![Demo](docs/demo.gif)

**To record the demo (1–2 min):**

1. Start the app (`uvicorn app.main:app --reload`) and open `http://localhost:8000`.
2. Record your screen (Windows: **Xbox Game Bar**, `Win + G`; or [ScreenToGif](https://www.screentogif.com/)).
3. Show the three tool paths:
   - **Math:** `What is math.sqrt(2025) * 1.873?` → uses `calculator`
   - **News:** `Latest OpenAI announcements` → uses `search_web`
   - **Summarize:** `Summarize https://python.org` → uses `read_webpage`
4. Export as `docs/demo.gif` (and a still frame as `docs/screenshot.png`).

---

## Installation

### 1. Create a virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Fill in your keys in `.env`:

| Variable         | Required | Description                                  |
| ---------------- | -------- | -------------------------------------------- |
| `OPENAI_API_KEY` | ✅       | OpenAI API key (used by all three agents)    |
| `TAVILY_API_KEY` | ✅       | Tavily key (used by the `search_web` tool)   |
| `MODEL_NAME`     | –        | Chat model (default `gpt-4o-mini`)           |
| `HOST` / `PORT`  | –        | Server bind address (default `0.0.0.0:8000`) |

---

## Usage

```bash
uvicorn app.main:app --reload
```

- **Web interface:** <http://localhost:8000>
- **Interactive API docs:** <http://localhost:8000/docs>

In the web UI, type a question and click **Ask**. The answer renders as Markdown, and a badge shows the tools used (`🔧 search_web`, `🔧 read_webpage ×3`) or **`🚫 No tools used`**.

---

## Example Requests

**`POST /chat`**

```jsonc
// request
{ "message": "Latest OpenAI announcements" }

// response
{
  "response": "…final answer in Markdown…",
  "tools_used": [
    { "name": "search_web",   "count": 1 },
    { "name": "read_webpage", "count": 3 }
  ]
}
```

`tools_used` is an empty list when the model answered without any tool.

**curl:**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"What is math.sqrt(2025) * 1.873?\"}"
```

**API summary:**

| Method | Path      | Description                                           |
| ------ | --------- | ----------------------------------------------------- |
| GET    | `/`       | Serves the web interface (HTML)                       |
| GET    | `/health` | Liveness check → `{"status": "healthy"}`              |
| POST   | `/chat`   | Runs the workflow → returns the answer and tools used |

---

## Project Structure

```
multi-agent-ai/
├── app/
│   ├── agents/          # coordinator.py, researcher.py, summarizer.py
│   ├── graphs/          # graph.py (LangGraph workflow) + state.py (shared state)
│   ├── tools/           # search.py, webpage.py, calculator.py + registry.py
│   ├── api/             # chat.py (FastAPI router)
│   ├── core/            # config.py, logger.py
│   ├── models/          # Pydantic schemas
│   ├── prompts/         # Agent system prompts (.txt)
│   ├── services/        # llm.py (shared LLM client)
│   ├── utils/           # prompt_loader.py
│   ├── memory/          # (reserved for conversation memory)
│   └── main.py          # FastAPI entrypoint (serves API + web UI)
├── static/              # index.html, style.css, app.js (web interface)
├── scripts/             # search_demo.py, test_tools.py (manual checks)
├── tests/               # test_config.py, test_health.py
├── docs/                # screenshots / demo assets
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml       # black / ruff / pytest config
├── LICENSE
└── README.md
```

---

## Tools

Registered in `app/tools/registry.py` and available to the Researcher:

| Tool           | Purpose                                    |
| -------------- | ------------------------------------------ |
| `search_web`   | Web search via Tavily for up-to-date info  |
| `read_webpage` | Fetch and extract the content of a URL     |
| `calculator`   | Safely evaluate mathematical expressions   |

> **Note on the calculator:** small models like `gpt-4o-mini` often answer *trivial* arithmetic (e.g. `5 + 6`) directly instead of calling the tool — that's expected model behavior, not a bug. It reliably calls `calculator` for expressions it can't compute mentally (large numbers, `math.sqrt(...)`, etc.). Set `MODEL_NAME=gpt-4o` for more consistent tool use.

---

## Development

Install dev tools and run the linters/formatter:

```bash
pip install -r requirements-dev.txt

ruff check .        # lint
black .             # format
pytest              # test
```

Configuration for all three lives in `pyproject.toml`.

---

## Testing

```bash
pytest
```

- `tests/test_config.py` — configuration loading, defaults, key stripping & validation
- `tests/test_health.py` — web interface (`/`) and `/health` endpoints

Manual, run-it-yourself scripts (make real API calls; run from the project root):

```bash
python scripts/search_demo.py   # exercise the search / calculator tools
python scripts/test_tools.py    # end-to-end tool-routing check across sample queries
```

---

## Run with Docker

```bash
docker compose up --build
```

---

## Future Improvements

- 🧠 **Conversation memory** — persist history across turns (the `app/memory/` package is reserved for this).
- 🔄 **Streaming responses** — stream tokens to the UI as they're generated.
- 🗂️ **Multi-turn chat UI** — show a running conversation instead of single Q&A.
- 🔐 **Auth & rate limiting** — protect the `/chat` endpoint for public deployment.
- 🧰 **More tools** — code execution, file/document Q&A, database lookups.
- 📊 **Observability** — tracing (LangSmith) and structured request logging.
- ☁️ **Deployment** — CI/CD and a hosted demo.

---

## License

Licensed under the **MIT License**. See [LICENSE](LICENSE).
