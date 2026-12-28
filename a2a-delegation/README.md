# A2A Specialist Agents (OpenRouter + Google ADK)

Three A2A (Agent-to-Agent) specialists for customer support, fronted by a coordinator that routes questions to the right specialist.

- `product_agent.py` (port 9001) and `billing_agent.py` (port 9002) are built with **Google ADK** and run on **OpenRouter** via `LiteLlm`.
- `coordinator.py` is built with the **Strands Agents SDK** and discovers the specialists via their agent cards.
- `mock_data.py` holds the sample product catalog and invoice records used by the two specialists.

## What each agent does

| Agent | Port | Framework | Role |
|-------|------|-----------|------|
| `billing_agent.py` | 9002 | Google ADK | Invoices, duplicate charges, payment status, refund requests (queued for human approval only) |
| `product_agent.py` | 9001 | Google ADK | Plan features, pricing, SSO, seats, API rate limits, plan comparisons |
| `coordinator.py` | — | Strands | Discovers the specialists via their agent cards and routes each question (or parts of it) to the matching specialist |

All three run on **OpenRouter**, so no AWS credentials are needed (the original `botocore.exceptions.NoCredentialsError` came from Strands defaulting to AWS Bedrock — that's been replaced with OpenRouter).

## Prerequisites

- Python 3.10+
- A virtualenv with the project deps installed

## Setup

1. **Create and activate a venv** (if you haven't already):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install 'google-adk' 'strands-agents[a2a]' uvicorn python-dotenv
   ```

2. **Configure your OpenRouter key.**

   Edit `.env` and replace the dummy value with your real key:

   Get a key at https://openrouter.ai/keys. Then edit `.env`:

   ```
   OPENROUTER_API_KEY=sk-or-your-real-key-here
   ```

   Set the specialist and coordinator model IDs in `.env`. They are separate settings, so you can use different models:

   ```
   SPECIALIST_MODEL=openrouter/nvidia/nemotron-3.5-lightning:free
   COORDINATOR_MODEL=openrouter/nvidia/nemotron-3.5-lightning:free
   ```

   Each agent reads `.env` automatically via `python-dotenv`. You can also `export OPENROUTER_API_KEY=...` instead of using a `.env` file.

## How to try it

Run the two specialists first, then the coordinator:

```bash
# Terminal 1 — product specialist on port 9001
python product_agent.py

# Terminal 2 — billing specialist on port 9002
python billing_agent.py

# Terminal 3 — pass one question to the coordinator
python coordinator.py "Does the Pro plan include SSO?"
```

Other sample questions (also shown as comments in `coordinator.py`):

1. **"Does the Pro plan include SSO?"** — product only
2. **"I'm customer acme. I think I was charged twice in November."** — billing only
3. **"I was charged twice for Pro in November, and does Pro include audit logs? If not, what do I need?"** — both specialists
4. **"What's the weather in Paris?"** — neither (coordinator reports it can't answer)

Each ADK specialist exposes itself over A2A via `to_a2a()` and is served with `uvicorn`. The coordinator fetches each specialist's agent card at startup to build its routing tools.

## Troubleshooting

**`OPENROUTER_API_KEY is not set`** — create or fix your `.env` file (or export the variable) and re-run.

**Specialist unreachable** — start `product_agent.py` on port 9001 and `billing_agent.py` on port 9002 before `coordinator.py`, and confirm both ports are free.

**`botocore.exceptions.NoCredentialsError`** — means an agent is still trying to use AWS Bedrock. Both ADK specialists now use `LiteLlm` pointed at OpenRouter, so make sure you're running the updated files and not a cached/stale copy.
