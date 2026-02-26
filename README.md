# Content Generation Engine

This project is an AI-powered Content Calendar Strategist utilizing LangGraph for complex agentic workflows and FastAPI for a professional, scalable API backend.

## Project Architecture

The codebase has been refactored into a standardized `src/` layout:

```text
content_calendar_project/
├── .env
├── pyproject.toml
├── uv.lock
└── src/
    ├── api/                  # ⟷ All API specific related things
    │   ├── main.py           # FastAPI entrypoint
    │   ├── core/
    │   │   └── config.py     # API settings
    │   ├── routes/
    │   │   └── content.py    # FastAPI Endpoints
    │   └── schemas/
    │       └── content.py    # Pydantic schemas
    ├── services/             # ⟷ Wrapper Services
    │   ├── graph_service.py  # Wrapping internal workflow for API
    │   └── pdf_service.py    # PDF Export Generator
    ├── graph/                # ⟷ Core LangGraph Engine
    │   ├── workflow.py       # Builder configuration (formerly graph.py)
    │   ├── agents.py
    │   ├── memory.py
    │   └── state.py
    └── frontend/             # ⟷ The Streamlit Frontend
        └── app.py
```

## Running the Application

Because all code is housed inside `src/`, run commands should be executed from the root of the project using the package namespace.

### 1. Start the API Backend (FastAPI)

```bash
uv run uvicorn src.api.main:app --reload
```
Once running, you can access the interactive Swagger API documentation at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Start the Frontend Editor (Streamlit)

```bash
uv run streamlit run src/frontend/app.py
```
