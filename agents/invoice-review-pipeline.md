# Invoice Review Pipeline

**Code:** [invoice_review_pipeline.py](invoice_review_pipeline.py) · Run: `python3 invoice_review_pipeline.py`

## Problem
Manual invoice review is slow and inconsistent; a naive "ask the LLM" approach hallucinates amounts and cannot be trusted with payments.

## Design
Extraction first (value + confidence + source location) → deterministic validation → RAG-style three-way matching against PO/contract/policy → confidence-based human-in-the-loop → value limits → audit. Invoice text is data, never instructions: prompt injection is rejected with a security flag.

## Demo scenarios
Clean invoice auto-approved; low-confidence total routed to human review; injection invoice rejected.

## Related
[LLM invoice review case study](../case-studies/02-llm-invoice-review.md)
