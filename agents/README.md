# Runnable Agents & AI Systems

Working code behind the frameworks in this portfolio. Each system has a
`.md` design doc (problem, design, demo scenarios) and a `.py` runnable
implementation. Pure Python standard library — no API keys, no installs.

| Demo | Run | What it proves |
|---|---|---|
| [Bounded-autonomy agent](bounded-autonomy-agent.md) · [code](bounded_autonomy_agent.py) | `python3 bounded_autonomy_agent.py` | Autonomy earned per action type, typed idempotent tools, multi-signal confidence, human approval queues, audit log |
| [RAG eval harness](rag-eval-harness.md) · [code](rag_eval_harness.py) | `python3 rag_eval_harness.py` | Retrieval quality measured separately from answer quality; permissions and freshness enforced in the data layer; leak count must be zero |
| [Invoice review pipeline](invoice-review-pipeline.md) · [code](invoice_review_pipeline.py) | `python3 invoice_review_pipeline.py` | Extraction → validation → matching → confidence-based human-in-the-loop; prompt-injection defence |
| [Multi-agent workflow](multi-agent-workflow.md) · [code](multi_agent_workflow.py) | `python3 multi_agent_workflow.py` | Orchestrator routing to specialist agents in parallel, critic pass scoring/flagging, PII redaction verdict, audit trail |
| [Production agent stack](production-agent-stack.md) · [code](production_agent_stack.py) | `python3 production_agent_stack.py` | Context engineering with token budget, selective memory (TTL/PII/scope), response caching with hit rate, boundaries, delegation limits, termination/kill switch, grounding check, tool recovery, latency/cost/business-value metrics |

Design notes: [bounded autonomy](../frameworks/bounded-autonomy.md) ·
[retrieval vs answer quality](../frameworks/retrieval-vs-answer-quality.md) ·
[evals that matter](../frameworks/evals-that-matter.md)

These are reference implementations of the product patterns I specify in
enterprise systems, simplified so the architecture is readable in one sitting.
