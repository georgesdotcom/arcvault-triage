# ArcVault AI Intake and Triage Pipeline

LangGraph pipeline that reads support messages, classifies them, extracts details, routes them to a queue, flags escalations and saves a structured record. All data is synthetic.

## Flow

classify and enrich (in parallel) -> route -> escalation check -> summarize -> write

See `graph_diagram.png`, `prompts.md` and `ArcVault_Architecture.pdf`.

## Files

| File | Role |
|---|---|
| state.py | TriageState (the data passed between steps) |
| graph.py | Builds the LangGraph |
| nodes.py | One function per step, routing and escalation rules |
| gemini_llm.py | Real model steps (classify, enrich, summarize) |
| fake_llm.py | Rule-based stand-in for tests without the model |
| llm.py | Model setup (Gemini default, Ollama optional) |
| queue_writer.py | Writes outputs/<queue>.jsonl and outputs/all_records.json |
| app.py | FastAPI webhook POST /intake |
| sample_messages.py, run_samples.py | The 5 sample messages and the script that runs them |
| test_graph_quick.py | Quick test with 3 messages |
| make_diagram.py | Generates the graph text (graph_diagram.md) |

## Setup (Windows, PowerShell)

```
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install langgraph langchain-core langchain-ollama langchain-google-genai fastapi uvicorn pydantic pytest python-dotenv
```

Create a `.env` file in this folder with your own key (never commit it):

```
GEMINI_API_KEY=your_key_here
```

## Run

Without the model (stand-in, default):

```
.\.venv\Scripts\python.exe run_samples.py
```

With Gemini:

```
$env:USE_FAKE_LLM = "0"
.\.venv\Scripts\python.exe run_samples.py
```

Webhook, then open http://127.0.0.1:8000/docs and use POST /intake:

```
.\.venv\Scripts\python.exe -m uvicorn app:app --port 8000
```

Set `LLM_PROVIDER=ollama` to use an Ollama server instead of Gemini.

## Routing and escalation

- Bug Report and Incident/Outage -> Engineering, Feature Request -> Product, Billing Issue -> Billing, Technical Question -> IT/Security.
- Escalation queue (flag true, with reasons): confidence below 0.70, a phrase such as outage, down for all users, multiple users affected, all users or data loss, an Incident/Outage, or a billing amount above $500.

## Status

- Stand-in run: 5 of 5 sample messages correct, 2 escalated (sample 3 billing above $500, sample 5 outage phrase).
- Run with the real model: pending, Gemini returned 503 UNAVAILABLE (high demand) on 7 Dec 2026.

## Licences (open source only)

| Package | Licence |
|---|---|
| langgraph, langchain-core, langchain-google-genai, langchain-ollama | MIT |
| fastapi, pydantic, pytest | MIT |
| uvicorn, python-dotenv | BSD-3-Clause |

This project: MIT.