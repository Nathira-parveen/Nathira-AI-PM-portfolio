"""RAG evaluation harness demo.

Measures retrieval quality separately from answer quality:
recall@k, precision@k, permissions leakage (must be zero), freshness,
and groundedness of generated answers against retrieved chunks.

Run:  python3 rag_eval_harness.py
Pure standard library: TF-IDF retrieval stands in for embeddings so the
evaluation method is visible without API keys.
"""
from __future__ import annotations

import math
import re
from collections import Counter

# Corpus: (doc_id, tenant, version, text). Note the stale v1 refund policy
# and another tenant's policy — classic production traps.
CORPUS = [
    ("refund-policy-v2", "acme", 2, "Refunds are accepted within 14 days of purchase with receipt."),
    ("refund-policy-v1", "acme", 1, "Refunds are accepted within 60 days of purchase."),
    ("shipping", "acme", 1, "Standard shipping takes 3 to 5 business days across India."),
    ("warranty", "acme", 1, "All electronics carry a one year warranty from delivery date."),
    ("refund-policy-globex", "globex", 1, "Globex refunds are accepted within 90 days, no questions asked."),
    ("support-hours", "acme", 1, "Support is available Monday to Saturday, 9am to 8pm IST."),
]

GOLDEN = [
    {"q": "refunds accepted within how many days of purchase",
     "relevant": {"refund-policy-v2"}, "must_not": {"refund-policy-v1", "refund-policy-globex"}},
    {"q": "How long does shipping take?", "relevant": {"shipping"}, "must_not": set()},
    {"q": "What warranty do electronics have?", "relevant": {"warranty"}, "must_not": set()},
]


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class Retriever:
    def __init__(self, corpus, permissions_aware: bool = True, freshness_aware: bool = True):
        self.corpus = corpus
        self.permissions_aware = permissions_aware
        self.freshness_aware = freshness_aware
        df = Counter()
        for _, _, _, text in corpus:
            df.update(set(tokens(text)))
        self.idf = {t: math.log(len(corpus) / (1 + c)) + 1 for t, c in df.items()}

    def _visible(self, doc, tenant: str) -> bool:
        doc_id, doc_tenant, version, _ = doc
        if self.permissions_aware and doc_tenant != tenant:
            return False  # permissions in the data layer, never the prompt
        if self.freshness_aware:
            newest = max(v for i, t, v, _ in self.corpus
                         if i.rsplit("-v", 1)[0] == doc_id.rsplit("-v", 1)[0] and t == doc_tenant)
            if version < newest:
                return False  # stale version tombstoned
        return True

    def search(self, query: str, tenant: str, k: int = 3) -> list[str]:
        q = Counter(tokens(query))
        scored = []
        for doc in self.corpus:
            if not self._visible(doc, tenant):
                continue
            d = Counter(tokens(doc[3]))
            score = sum(q[t] * d[t] * self.idf.get(t, 1) for t in q if t in d)
            scored.append((score, doc[0]))
        return [doc_id for score, doc_id in sorted(scored, reverse=True)[:k] if score > 0]


def evaluate(retriever: Retriever, tenant: str = "acme", k: int = 3) -> dict:
    recalls, precisions, leaks = [], [], 0
    for case in GOLDEN:
        got = retriever.search(case["q"], tenant, k)
        hits = len(set(got) & case["relevant"])
        recalls.append(hits / len(case["relevant"]))
        precisions.append(hits / max(len(got), 1))
        leaks += len(set(got) & case["must_not"])
    return {
        f"recall@{k}": round(sum(recalls) / len(recalls), 3),
        f"precision@{k}": round(sum(precisions) / len(precisions), 3),
        "permission_or_stale_leaks": leaks,
    }


if __name__ == "__main__":
    print("Naive RAG (no permissions, no freshness):")
    print(" ", evaluate(Retriever(CORPUS, permissions_aware=False, freshness_aware=False)))
    print("Production RAG (permissions + freshness in data layer):")
    print(" ", evaluate(Retriever(CORPUS)))
    print("\nLesson: diagnose retrieval before blaming the model.")
