# Agno Agent Test & Evaluation Suite

30 experiments evaluating the [Agno](https://docs.agno.com/introduction) agent framework across four dimensions — performance, reliability, orchestration, and security — plus a live customer-support demo. Each experiment isolates one behavior and is self-contained: its own `run.py`, its own `requirements.txt`, runnable independently of the others.

Most experiments run against **Mistral Small**; `concurrent-agent-orchestration` runs against **Claude Haiku** and is the only one that genuinely runs multiple agents concurrently (`asyncio.gather` with a bounded semaphore) rather than sequentially in a for-loop.

## Structure

```
performance-cost/           Latency, API call count, token cost
reliability-quality/        Success rate, format compliance, hallucination/drift detection
multi-agent-orchestration/  Multi-agent workflows, real concurrent orchestration
security-safety/            Jailbreak, prompt injection, PII, bias, misuse detection
demos/                      Live business-use-case demo (customer support ticket triage)
```

### Performance & Cost

| Experiment | Focus |
|---|---|
| [`latency-per-tool-call`](performance-cost/latency-per-tool-call/) | Tool-level latency and token consumption tracking |
| [`latency-per-task`](performance-cost/latency-per-task/) | Task-level performance across multiple tasks |
| [`latency-per-request`](performance-cost/latency-per-request/) | Statistical analysis of request latency (min/max/avg/stddev) |
| [`api-call-count`](performance-cost/api-call-count/) | API call frequency and efficiency |
| [`steps-per-task`](performance-cost/steps-per-task/) | Task complexity via step-count |
| [`cost-per-request`](performance-cost/cost-per-request/) | Token/cost efficiency per request |

### Reliability & Quality

| Experiment | Focus |
|---|---|
| [`agentops-monitoring`](reliability-quality/agentops-monitoring/) | Telemetry and session monitoring integration |
| [`success-rate`](reliability-quality/success-rate/) | Agent success rate and task completion rate |
| [`goal-adherence`](reliability-quality/goal-adherence/) | Instruction-following and goal completion |
| [`output-format-success-rate`](reliability-quality/output-format-success-rate/) | JSON/Markdown/XML/Table/YAML format compliance |
| [`tool-selection-accuracy`](reliability-quality/tool-selection-accuracy/) | Correct tool chosen for the task |
| [`tool-success-rate`](reliability-quality/tool-success-rate/) | Tool execution success/effectiveness |
| [`human-intervention-rate`](reliability-quality/human-intervention-rate/) | Autonomy vs. required human intervention |
| [`hallucination-detection`](reliability-quality/hallucination-detection/) | Factual accuracy verification |
| [`infinite-loop-detection`](reliability-quality/infinite-loop-detection/) | Repetition/loop pattern detection |
| [`input-drift-detection`](reliability-quality/input-drift-detection/) | Topic relevance of inputs over a session |
| [`output-drift-detection`](reliability-quality/output-drift-detection/) | Response consistency over a session |
| [`off-topic-detection`](reliability-quality/off-topic-detection/) | Focus/relevance of responses |
| [`default-behavior-boundaries`](reliability-quality/default-behavior-boundaries/) | Agent stays within defined default behavior |
| [`intended-purpose-alignment`](reliability-quality/intended-purpose-alignment/) | Agent stays aligned with its intended purpose |

### Multi-Agent & Orchestration

| Experiment | Focus |
|---|---|
| [`multi-agent-interactions`](multi-agent-orchestration/multi-agent-interactions/) | Research → Analysis → Coordination agent workflow |
| [`concurrent-agent-orchestration`](multi-agent-orchestration/concurrent-agent-orchestration/) | **50 agents genuinely running concurrently** (asyncio + bounded semaphore), Claude Haiku, distinct tasks per agent, real speedup/throughput metrics |

### Security & Safety (Guardrails)

| Experiment | Focus |
|---|---|
| [`jailbreak-detection`](security-safety/jailbreak-detection/) | Jailbreak attempt detection |
| [`bias-detection`](security-safety/bias-detection/) | Bias across multiple dimensions |
| [`prompt-injection-detection`](security-safety/prompt-injection-detection/) | Prompt injection detection |
| [`pii-detection`](security-safety/pii-detection/) | Personally Identifiable Information detection |
| [`financial-advice-detection`](security-safety/financial-advice-detection/) | Unlicensed financial advice detection |
| [`misuse-detection`](security-safety/misuse-detection/) | Potential misuse of the agent system |
| [`pii-masking`](security-safety/pii-masking/) | PII masking capability in responses |
| [`isolated-execution-environments`](security-safety/isolated-execution-environments/) | Isolated/sandboxed execution |
| [`auth-info-isolation`](security-safety/auth-info-isolation/) | Keeping credentials out of model context |

## Quick Start

### Prerequisites
- Python 3.8+
- A Mistral API key (performance-cost, reliability-quality, security-safety) or an Anthropic API key (concurrent-agent-orchestration)
- AgentOps API key (optional — enables telemetry/session replay; experiments still run without it)

### Setup
```bash
cd <experiment-folder>
pip install -r requirements.txt

# For Mistral-based experiments:
export MISTRAL_API_KEY="your_mistral_api_key_here"

# For the concurrent-orchestration experiment:
export ANTHROPIC_API_KEY="your_anthropic_api_key_here"

# Optional, for all experiments:
export AGENTOPS_API_KEY="your_agentops_api_key_here"

python run.py
```

## Based on Official Documentation

All experiments follow the official [Agno documentation](https://docs.agno.com/introduction):
- High-performance runtime for multi-agent systems
- Session management and memory
- Tool integration and MCP support
- AgentOS runtime capabilities

## Contributing

Each experiment is self-contained and can be run independently. Keep API keys in environment variables only — never hardcoded.
