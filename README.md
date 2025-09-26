# Chatbot Project (LangGraph-style + FastAPI + WebSocket)

Production-ready scaffold for a multi-agent chatbot with per-agent streaming and final consolidation.

## Features

- Initial short-message detector with immediate reply or routing
- Router determines relevant domain agents: Timesheet, Leave, FAQ
- Parallel domain agent execution with per-agent partial streaming
- Consolidator merges multi-agent outputs into one coherent response
- FastAPI WebSocket for real-time updates and final response

## Project Structure

See `chatbot_project/` for a modular layout under `app/` with agents and workflow orchestrator.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r chatbot_project/requirements.txt
```

## Run Server

```bash
uvicorn chatbot_project.app.main:app --reload
```

WebSocket endpoint: `ws://localhost:8000/ws/chat`

## WebSocket Contract

Client -> Server message:

```json
{
  "user_id": "u1",
  "session_id": "s1",
  "message": "What's my timesheet status?"
}
```

Server -> Client streaming messages:

```json
{ "partial_response": "...", "agent": "timesheet" }
```

Final message:

```json
{ "response": "Final consolidated answer", "requires_human": false }
```

## Testing

```bash
pytest -q
```

## Notes

- `app/llm_client.py` simulates Gemini 2.5 Flash. Replace internals with real SDK.
- The workflow uses an internal orchestrator that mimics LangGraph-style nodes/edges.


