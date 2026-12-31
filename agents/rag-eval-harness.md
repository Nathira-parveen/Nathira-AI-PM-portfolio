# RAG Eval Harness

**Code:** [rag_eval_harness.py](rag_eval_harness.py) · Run: `python3 rag_eval_harness.py`

## Problem
Most RAG failures are retrieval failures wearing a generation costume. Without separate retrieval metrics, teams tune the wrong layer.

## Design
- Golden dataset with relevant and must-not-retrieve documents
- Recall@k and precision@k measured separately from answer quality
- Permissions enforced in the data layer, never the prompt
- Freshness: stale versions tombstoned
- Leak count as a guardrail metric — must be zero

## Demo result
Naive RAG leaks the stale 60-day refund policy and another tenant's policy (2 leaks). Production RAG leaks 0.

## Related
[Retrieval vs answer quality](../frameworks/retrieval-vs-answer-quality.md) · [Evals that matter](../frameworks/evals-that-matter.md)
