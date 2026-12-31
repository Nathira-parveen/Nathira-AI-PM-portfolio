# LLM Invoice Review — Extraction, Validation, RAG Matching

**Role:** AI Product Manager, EPAM Systems · **Domain:** Enterprise finance operations

## Problem
Manual invoice review is slow, inconsistent and hard to audit. A naive "ask the LLM" approach hallucinates amounts and cannot be trusted with payments.

## Architecture I specified
1. **Extraction first** — OCR/layout understanding into structured JSON, with confidence and source location per field
2. **Validation second** — deterministic rules (totals, tax, duplicates) that never depend on model mood
3. **RAG for matching** — retrieve the purchase order, contract and policy to three-way match
4. **Human-in-the-loop by confidence** — auto-approve only high-confidence, low-value invoices; route the rest with evidence attached
5. **Audit everywhere** — every decision traceable to source documents

## Evals
- Extraction accuracy per field; retrieval recall for matching documents
- False auto-approval rate as the guardrail metric (the expensive error)
- Straight-through processing rate as the value metric
- Adversarial cases, including prompt injection embedded in invoice text

## PM lesson
"Extraction first, validation second, RAG for matching and policy, human-in-the-loop for low confidence." That ordering is the difference between a demo and a system finance will sign off.
