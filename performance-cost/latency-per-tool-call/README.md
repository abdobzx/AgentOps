# Latency per tool call

Measures tool-level latency and token consumption for an Agno agent (Mistral Small) using Google Search as its tool, with AgentOps monitoring wired in for session replay.

## Files

- `run.py` — the experiment: agent setup, task, and latency/token measurement
- `check_setup.py` — verifies imports and environment without needing an API key
- `requirements.txt` — Python dependencies

## Setup

```bash
pip install -r requirements.txt
export MISTRAL_API_KEY="your_mistral_api_key_here"
# optional, enables AgentOps session replay:
export AGENTOPS_API_KEY="your_agentops_api_key_here"
```

## Running

```bash
# 1. verify the environment (no API key required)
python check_setup.py

# 2. run the experiment
python run.py
```
