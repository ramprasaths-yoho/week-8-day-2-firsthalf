# Week 8 Day 2 — AI Agents + Capstone

This project implements both tasks from the supplied Week 8 Day 2 brief.

## Requirements
- Python 3.10+
- Install dependencies: `python -m pip install -r requirements.txt`

## Run

From this folder:

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.task1_error_recovery
python -m src.task2_agent_memory
```

## Task 1 — Error recovery
`get_sales` returns an error observation for an invalid month. The agent can correct
the argument and retry. Each tool has a maximum of two retries. Tool arguments are
parsed with `json.loads`; malformed JSON is rejected safely without executing it.

The demo runs four scenarios:
1. Invalid month, then corrected month.
2. Malformed JSON arguments.
3. Repeated invalid month until the retry limit.
4. A valid month immediately.

## Task 2 — Agent memory
- Short-term memory is a message list trimmed with a sliding window.
- Long-term facts are stored in a persistent local Qdrant database (`storage/qdrant`).
- Facts are embedded with a deterministic feature-hashing encoder, so the project
  works offline without downloading a model.
- Each new run retrieves the three most relevant facts and adds them to the system
  prompt. Facts include timestamps and an expiry date (bonus challenge).
- `list` and `delete <fact-id>` commands are demonstrated in the CLI.

### Privacy note
Long-term memory may retain personal or confidential information beyond a single
conversation. Store only information that is necessary and permitted, disclose that
memory is being used, set expiry periods, and provide a way to inspect and delete
stored facts. Do not store passwords, secrets, or sensitive personal information.

If Qdrant cannot be installed in the current environment, install the dependencies
from `requirements.txt` before running the memory task. Qdrant local mode does not
require a separate server.

## Project structure

```text
week8_day2_firsthalf/
├── src/
│   ├── __init__.py
│   ├── task1_error_recovery.py
│   ├── task2_agent_memory.py
│   ├── error_agent.py
│   ├── memory_store.py
│   └── embeddings.py
├── tests/
│   ├── test_error_agent.py
│   └── test_memory_store.py
├── requirements.txt
└── README.md
```
