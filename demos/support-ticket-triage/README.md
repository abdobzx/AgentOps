# Concurrent Support Ticket Triage

A live demo: 50 real-looking support tickets, triaged **simultaneously** by independent AI agents, in the time it takes to make coffee.

## The problem

A support queue doesn't get read in priority order - it gets read in arrival order. The ticket from a customer whose account was just compromised sits behind twelve "when's dark mode coming" messages until a human happens to scroll past it. First-touch triage (read, categorize, gauge urgency, draft an opening response) is repetitive, time-consuming, and the exact kind of work that doesn't need a human doing it first.

## What this does

Each ticket is handed to its own independent AI agent. All of them run **at the same time** (not one after another) and each returns:

- **Category** - Billing, Technical Issue, Account Access, Shipping, Feature Request, Complaint, Refund, Security, General
- **Priority** - P0 (Critical) through P3 (Low), based on real urgency signals in the text
- **Sentiment** - is this customer angry, frustrated, confused, neutral, or satisfied
- **Summary** - one sentence, so a human can scan the whole queue in seconds
- **A ready-to-send first response** - drafted, not written from scratch

The result: critical and high-priority tickets are surfaced *before* a human opens the queue, not somewhere in the middle of it.

## Why concurrent, not sequential

Running 50 tickets one at a time through a single agent is the obvious way to build this - and it's what most "AI ticket triage" demos actually do under the hood. This one genuinely runs many agents in flight at once (bounded to a safe concurrency limit so it doesn't get rate-limited), which is the difference between "an AI that summarizes your queue" and "an AI system that can actually keep up with your queue's volume."

## What you'll see

- A live progress bar as tickets are triaged
- A sorted results table (most urgent first) with color-coded priority
- A business-impact summary: total time, **measured** API cost (not an estimate - computed from actual token usage at published Claude Haiku pricing), and how many hours of manual triage this replaces

## Running it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your_key_here"
python triage_demo.py
```

Optional flags:
```bash
python triage_demo.py --agents 20 --concurrency 5   # smaller/slower run
python triage_demo.py --agents 50 --concurrency 10  # default
```

The 50 sample tickets in `tickets.py` are illustrative, written to cover a realistic mix of categories, tones, and urgency - swap in real (anonymized) tickets to demo against an actual queue.
