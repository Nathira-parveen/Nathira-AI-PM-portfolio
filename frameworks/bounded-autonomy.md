# Bounded Autonomy for Agents

A chatbot answers; an agent acts. A wrong action costs more than a wrong answer, so autonomy must be earned per action type:

- **Act alone:** low-risk, reversible (answer from knowledge base, send a reminder)
- **Confirm first:** medium-risk writes ("I'll move you to Friday 3 pm — correct?")
- **Human approval:** irreversible or high-value (large refunds, deletions, regulated advice)
- **Never:** outside granted scope, however politely asked — also the prompt-injection defence

Supporting design: typed, permission-scoped, idempotent tools; deterministic state machine for the critical path with the LLM for intent and recovery; confidence from multiple signals, never model self-report; full audit trail; context-rich human handover.

Metrics: task success and false-action rate beside containment, so the team cannot "win" by trapping users.
