# Bounded-Autonomy Agent

**Code:** [bounded_autonomy_agent.py](bounded_autonomy_agent.py) · Run: `python3 bounded_autonomy_agent.py`

## Problem
A chatbot answers; an agent acts. A wrong action costs more than a wrong answer, so autonomy must be earned per action type.

## Design
- Policy table: act alone / confirm first / human approval / never
- Typed, permission-scoped, idempotent tools (duplicate refunds suppressed)
- Confidence from multiple signals, never model self-report
- Human approval queue for irreversible or high-value actions
- Full audit log of every decision

## Demo scenarios
FAQ answered alone; booking asks for confirmation; small refund confirmed then duplicate-suppressed on retry; large refund queued then approved; out-of-scope data sharing refused; low-confidence request handed to a human with context.

## Related
[Bounded autonomy framework](../frameworks/bounded-autonomy.md)
