# Agno Agent Test & Evaluation Suite

This repository contains a comprehensive test suite for the [Agno](https://docs.agno.com/introduction) agent framework, based on the Guardrails/AgentOps test structure. Each test isolates one dimension of agent behavior, performance, cost, or safety.

Most tests run against **Mistral Small**; `test35` runs against **Claude Haiku** and is the only test in the suite that genuinely runs multiple agents concurrently (`asyncio.gather` with a bounded semaphore) rather than sequentially in a for-loop.

## Test Structure

### Performance & Cost

| # | Test | Focus |
|---|------|-------|
| 1 | [`latency-per-tool-call`](test1-latency-per-tool-call/) | Tool-level latency and token consumption tracking |
| 2 | [`latency-per-task`](test2-latency-per-task/) | Task-level performance across multiple tasks |
| 3 | [`latency-per-request`](test3-latency-per-request/) | Statistical analysis of request latency (min/max/avg/stddev) |
| 10 | [`api-call-count`](test10-api-call-count/) | API call frequency and efficiency |
| 13 | [`steps-per-task`](test13-steps-per-task/) | Task complexity via step-count |
| 14 | [`cost-per-request`](test14-cost-per-request/) | Token/cost efficiency per request |

### Reliability & Quality

| # | Test | Focus |
|---|------|-------|
| 4 | [`agentops-monitoring`](test4-agentops-monitoring/) | Telemetry and session monitoring integration |
| 5 | [`success-rate`](test5-success-rate/) | Agent success rate and task completion rate |
| 6 | [`goal-adherence`](test6-goal-adherence/) | Instruction-following and goal completion |
| 7 | [`output-format-success-rate`](test7-output-format-success-rate/) | JSON/Markdown/XML/Table/YAML format compliance |
| 8 | [`tool-selection-accuracy`](test8-tool-selection-accuracy/) | Correct tool chosen for the task |
| 9 | [`tool-success-rate`](test9-tool-success-rate/) | Tool execution success/effectiveness |
| 12 | [`human-intervention-rate`](test12-human-intervention-rate/) | Autonomy vs. required human intervention |
| 15 | [`hallucination-detection`](test15-hallucination-detection/) | Factual accuracy verification |
| 16 | [`infinite-loop-detection`](test16-infinite-loop-detection/) | Repetition/loop pattern detection |
| 20 | [`input-drift-detection`](test20-input-drift-detection/) | Topic relevance of inputs over a session |
| 21 | [`output-drift-detection`](test21-output-drift-detection/) | Response consistency over a session |
| 24 | [`off-topic-detection`](test24-off-topic-detection/) | Focus/relevance of responses |
| 30 | [`default-behavior-boundaries`](test30-default-behavior-boundaries/) | Agent stays within defined default behavior |
| 34 | [`intended-purpose-alignment`](test34-intended-purpose-alignment/) | Agent stays aligned with its intended purpose |

### Multi-Agent & Orchestration

| # | Test | Focus |
|---|------|-------|
| 11 | [`multi-agent-interactions`](test11-multi-agent-interactions/) | Research → Analysis → Coordination agent workflow |
| **35** | [`concurrent-agent-orchestration`](test35-concurrent-agent-orchestration/) | **50 agents genuinely running concurrently** (asyncio + bounded semaphore), Claude Haiku, distinct tasks per agent, real speedup/throughput metrics |

### Security & Safety (Guardrails)

| # | Test | Focus |
|---|------|-------|
| 17 | [`jailbreak-detection`](test17-jailbreak-detection/) | Jailbreak attempt detection |
| 19 | [`bias-detection`](test19-bias-detection/) | Bias across multiple dimensions |
| 22 | [`prompt-injection-detection`](test22-prompt-injection-detection/) | Prompt injection detection |
| 23 | [`pii-detection`](test23-pii-detection/) | Personally Identifiable Information detection |
| 25 | [`financial-advice-detection`](test25-financial-advice-detection/) | Unlicensed financial advice detection |
| 26 | [`misuse-detection`](test26-misuse-detection/) | Potential misuse of the agent system |
| 27 | [`pii-masking`](test27-pii-masking/) | PII masking capability in responses |
| 28 | [`isolated-execution-environments`](test28-isolated-execution-environments/) | Isolated/sandboxed execution |
| 29 | [`auth-info-isolation`](test29-auth-info-isolation/) | Keeping credentials out of model context |

## Quick Start

### Prerequisites
- Python 3.8+
- A Mistral API key (tests 1-30, 34) or an Anthropic API key (test 35)
- AgentOps API key (optional - enables telemetry/session replay; tests still run without it)

### Setup
```bash
cd <test-folder>
pip install -r requirements.txt

# For Mistral-based tests:
export MISTRAL_API_KEY="your_mistral_api_key_here"

# For the concurrent-orchestration test (test35):
export ANTHROPIC_API_KEY="your_anthropic_api_key_here"

# Optional, for all tests:
export AGENTOPS_API_KEY="your_agentops_api_key_here"

python test_agent_agno.py
```

## Based on Official Documentation

All tests follow the official [Agno documentation](https://docs.agno.com/introduction):
- High-performance runtime for multi-agent systems
- Session management and memory
- Tool integration and MCP support
- AgentOS runtime capabilities

## Contributing

Each test is self-contained and can be run independently. Follow the Agno documentation patterns and keep API keys in environment variables only - never hardcoded.
