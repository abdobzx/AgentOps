# First Test - Agno + Mistral-Small

This folder contains the first test implementation using the agno framework with mistral-small model, based on the Guardrails IBM test structure.

## Files

- `test_agent_agno.py` - Main test file with agno agent implementation
- `test_setup.py` - Setup verification script (no API key required)
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your API keys:
   - Get your Mistral API key from https://console.mistral.ai/
   - Set the environment variable:
     ```bash
     export MISTRAL_API_KEY="your_mistral_api_key_here"
     ```
   - Get your AgentOps API key and update it in the code (optional for monitoring)
   - Google Search tools work without additional API keys

## Running the Tests

### 1. Verify Setup (No API Key Required)
```bash
python test_setup.py
```

### 2. Run Full Tests (API Key Required)
```bash
export MISTRAL_API_KEY="your_mistral_api_key_here"
python test_agent_agno.py
```

## Test Structure

The implementation includes:

1. **Test**: Morocco national football team news query
2. **Tool Call Analysis**: Shows how the agent uses Google Search tools
3. **AgentOps Monitoring**: Tracks agent performance and operations

## Features

- Uses mistral-small model (as requested)
- Integrates Google Search tools for up-to-date information
- Includes AgentOps monitoring for observability
- Structured test output with clear formatting
- Error handling and completion status

## Notes

- The code follows the structure shown in the original test image
- Uses agno framework similar to crew.ai
- No data files are created (as requested)
- Focuses on the first test from the Guardrails IBM test suite
