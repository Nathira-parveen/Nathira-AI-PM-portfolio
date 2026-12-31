# Production Agent Stack

**Code:** [production_agent_stack.py](production_agent_stack.py) · Run: `python3 production_agent_stack.py`

## Problem
Most agent demos ignore what production demands: context limits, memory control, caching, boundaries, termination, grounding and cost.

## Design — five rules
Define boundaries (allowlist) · limit delegation (depth cap) · control memory (selective, TTL, PII redaction) · human approval · termination conditions (steps, cost, kill switch)

## Design — six production practices
Context engineering under a token budget · instructions separated from user data · selective memory write policy · response caching with hit rate · orchestration that minimises agents · guardrails and evaluation (grounding check, tool recovery, security scan, latency/cost/business-value metrics)

## Demo scenarios
Grounded answer, cache hit on repeat, out-of-scope refusal, prompt-injection refusal, delegation-limit handover, ungrounded-answer handover, metrics report.
