# Retrieval Quality vs Answer Quality

Most RAG failures are retrieval failures wearing a generation costume.

- Measure retrieval separately: recall@k and precision@k on a golden dataset
- Hybrid search (keyword + embeddings) with reranking beats either alone
- Embeddings capture meaning but are weak on numbers, names and negation
- Permissions belong in the data layer, never in the prompt
- Freshness is a feature: edited documents replace old chunks; deletions tombstone fast

Diagnosis order: was the right chunk retrieved? Was it ranked into context? Only then ask whether the model used it faithfully.
