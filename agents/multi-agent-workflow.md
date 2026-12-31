# Multi-Agent Workflow

**Code:** [multi_agent_workflow.py](multi_agent_workflow.py) · Run: `python3 multi_agent_workflow.py`

## Problem
Single-pass answers are too narrow for architecture reviews, vendor evaluation and product strategy — but agent-for-everything creates cost and chaos.

## Design
- Orchestrator routes to only the specialists a task needs (minimise complexity, not maximise agents)
- Research, data, compliance and cost specialists run in parallel with typed output
- Critic pass scores the ensemble, flags weak agents, can veto or demand redaction
- Audit trail for routing and critic decisions

## Demo scenarios
Churn question routed to research/data/cost and shipped; customer-facing summary with PII pulls in compliance and returns "ship with redaction".

## Related
[Builder projects](../case-studies/06-builder-projects.md)
