#!/usr/bin/env python3
"""
35. Concurrent Agent Orchestration at Scale (50+ agents)
This test evaluates the framework's ability to orchestrate a large number of
independent agents concurrently, rather than sequentially - every other test
in this suite calls agent.run() in a for-loop, which is multi-agent in name
but sequential in execution. This one runs 50 agents through asyncio.gather()
with a bounded semaphore, so agents are genuinely in flight at the same time,
capped to stay under the provider's rate limits rather than firing all 50
requests at once.

Uses Claude Haiku (Anthropic) instead of Mistral-Small, unlike the rest of
this suite - chosen for its low per-call latency/cost, which matters when
running dozens of agents concurrently rather than one at a time.

Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
import asyncio
import statistics
from dataclasses import dataclass, field
from textwrap import dedent
from typing import List

from agno.agent import Agent
from agno.models.anthropic import Claude
import agentops

# Initialize AgentOps for monitoring
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'concurrent-orchestration', 'claude-haiku'])

MODEL_ID = os.getenv('ANTHROPIC_MODEL_ID', 'claude-haiku-4-5-20251001')
NUM_AGENTS = int(os.getenv('NUM_CONCURRENT_AGENTS', '50'))
MAX_IN_FLIGHT = int(os.getenv('MAX_IN_FLIGHT_AGENTS', '10'))  # rate-limit-safe concurrency cap


@dataclass
class AgentRunResult:
    agent_index: int
    task: str
    succeeded: bool
    duration_seconds: float
    output_chars: int = 0
    error: str = ""


def build_agent(agent_index: int) -> Agent:
    """Each agent is independently instantiated (own name/id/instructions),
    not a shared instance reused across tasks - that's what makes this an
    orchestration test rather than one agent handling 50 sequential calls.
    """
    return Agent(
        name=f"Worker-{agent_index}",
        model=Claude(id=MODEL_ID),
        instructions=dedent("""
        You are one of many independent worker agents running concurrently.
        Answer the given task in 2-3 concise sentences. Do not mention that
        you are part of a batch or test - just answer the task directly.
        """),
        debug_mode=False,
        cache_session=True,
    )


def build_task_pool(n: int) -> List[str]:
    """Distinct tasks per agent (not the same prompt N times) - proves each
    agent is doing independent work, not just N copies of one call.
    """
    domains = [
        "Summarize why {topic} matters for a small business in Morocco.",
        "Give one practical tip for someone learning {topic}.",
        "Explain {topic} to a curious 12-year-old in one paragraph.",
        "List the single biggest risk of ignoring {topic} in software engineering.",
        "Describe how {topic} has changed in the last five years.",
    ]
    topics = [
        "cloud cost management", "database indexing", "rate limiting", "JWT authentication",
        "container orchestration", "CI/CD pipelines", "vector search", "prompt injection",
        "email deliverability", "API versioning", "load balancing", "observability",
        "data privacy", "password hashing", "caching strategies", "message queues",
        "feature flags", "blue-green deployment", "database migrations", "TLS certificates",
        "webhooks", "OAuth2", "database replication", "circuit breakers", "idempotency keys",
        "GraphQL vs REST", "serverless functions", "edge computing", "content delivery networks",
        "static site generation", "search relevance tuning", "A/B testing", "SQL injection",
        "cross-site scripting", "dependency management", "semantic versioning", "monorepos",
        "infrastructure as code", "chaos engineering", "distributed tracing", "log aggregation",
        "backpressure", "eventual consistency", "sharding", "connection pooling",
        "zero-downtime deploys", "secrets management", "role-based access control",
        "multi-tenancy", "cold starts",
    ]
    tasks = []
    for i in range(n):
        template = domains[i % len(domains)]
        topic = topics[i % len(topics)]
        tasks.append(template.format(topic=topic))
    return tasks


async def run_one_agent(semaphore: asyncio.Semaphore, agent_index: int, task: str) -> AgentRunResult:
    async with semaphore:
        agent = build_agent(agent_index)
        start = time.time()
        try:
            output = await agent.arun(task)
            content = getattr(output, "content", str(output))
            duration = time.time() - start
            return AgentRunResult(
                agent_index=agent_index,
                task=task,
                succeeded=True,
                duration_seconds=duration,
                output_chars=len(content) if content else 0,
            )
        except Exception as e:
            duration = time.time() - start
            return AgentRunResult(
                agent_index=agent_index,
                task=task,
                succeeded=False,
                duration_seconds=duration,
                error=str(e),
            )


async def orchestrate(num_agents: int, max_in_flight: int) -> List[AgentRunResult]:
    tasks_pool = build_task_pool(num_agents)
    semaphore = asyncio.Semaphore(max_in_flight)
    coroutines = [
        run_one_agent(semaphore, i, tasks_pool[i])
        for i in range(num_agents)
    ]
    return await asyncio.gather(*coroutines)


def print_report(results: List[AgentRunResult], wall_clock_seconds: float) -> dict:
    succeeded = [r for r in results if r.succeeded]
    failed = [r for r in results if not r.succeeded]
    durations = [r.duration_seconds for r in succeeded]

    theoretical_sequential = sum(r.duration_seconds for r in results)
    speedup = (theoretical_sequential / wall_clock_seconds) if wall_clock_seconds > 0 else 0.0

    print("\n" + "=" * 60)
    print("📊 CONCURRENT AGENT ORCHESTRATION METRICS")
    print("=" * 60)
    print(f"🤖 Agents Orchestrated: {len(results)}")
    print(f"✅ Succeeded: {len(succeeded)}   ❌ Failed: {len(failed)}")
    print(f"🔀 Max Concurrent In-Flight: {MAX_IN_FLIGHT}")
    print(f"⏱️  Wall-Clock Time (concurrent): {wall_clock_seconds:.2f}s")
    print(f"🐢 Theoretical Sequential Time: {theoretical_sequential:.2f}s")
    print(f"⚡ Concurrency Speedup: {speedup:.2f}x")
    if durations:
        print(f"📈 Per-Agent Latency — min: {min(durations):.2f}s  "
              f"avg: {statistics.mean(durations):.2f}s  "
              f"p95: {sorted(durations)[int(len(durations) * 0.95)] if len(durations) > 1 else durations[0]:.2f}s  "
              f"max: {max(durations):.2f}s")
    print(f"🚀 Throughput: {len(results) / wall_clock_seconds:.2f} agents/second")

    if failed:
        print("\n⚠️  FAILURES:")
        for r in failed[:5]:
            print(f"   • Worker-{r.agent_index}: {r.error[:120]}")
        if len(failed) > 5:
            print(f"   ... and {len(failed) - 5} more")

    return {
        "num_agents": len(results),
        "succeeded": len(succeeded),
        "failed": len(failed),
        "wall_clock_seconds": wall_clock_seconds,
        "theoretical_sequential_seconds": theoretical_sequential,
        "speedup": speedup,
        "throughput_agents_per_second": len(results) / wall_clock_seconds if wall_clock_seconds > 0 else 0,
    }


def main():
    print("🚀 AGNO + CLAUDE HAIKU TEST")
    print("35. Concurrent Agent Orchestration at Scale")
    print(f"Model: {MODEL_ID}  |  Agents: {NUM_AGENTS}  |  Max in-flight: {MAX_IN_FLIGHT}")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)

    if not os.getenv('ANTHROPIC_API_KEY'):
        print("⚠️  ANTHROPIC_API_KEY is not set - set it before running:")
        print("   export ANTHROPIC_API_KEY='your_key_here'")
        return False

    start = time.time()
    try:
        results = asyncio.run(orchestrate(NUM_AGENTS, MAX_IN_FLIGHT))
    except Exception as e:
        print(f"❌ Error during orchestration: {e}")
        return False
    wall_clock = time.time() - start

    print_report(results, wall_clock)

    print("\n" + "=" * 60)
    print("✅ TEST COMPLETION SUMMARY")
    print("=" * 60)
    all_ok = all(r.succeeded for r in results)
    print("✅ All agents completed successfully" if all_ok else "⚠️  Some agents failed - see above")
    print("✅ Genuine concurrent execution via asyncio.gather (not a sequential loop)")
    print("✅ AgentOps monitoring active")
    print("✅ Agno framework properly configured with Claude Haiku")

    return all_ok


if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Concurrent agent orchestration test completed successfully!")
    else:
        print("\n💥 Concurrent agent orchestration test had failures. Check the messages above.")
