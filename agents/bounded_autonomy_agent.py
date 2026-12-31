"""Bounded-autonomy agent demo.

A support agent that books, reschedules, refunds and messages customers —
with autonomy earned per action type, typed tools, idempotency, a
deterministic critical path, multi-signal confidence and a full audit log.

Run:  python3 bounded_autonomy_agent.py
No API keys needed: the "LLM" is a small rule-based intent parser so the
safety architecture is the star, not the model.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from enum import Enum


class Autonomy(Enum):
    ACT = "act alone"            # low-risk, reversible
    CONFIRM = "confirm first"    # medium-risk write
    APPROVE = "human approval"   # irreversible / high-value
    NEVER = "never"              # outside granted scope


# Policy table: autonomy is a product decision, encoded once.
POLICY = {
    "answer_faq": Autonomy.ACT,
    "send_reminder": Autonomy.ACT,
    "book_appointment": Autonomy.CONFIRM,
    "reschedule": Autonomy.CONFIRM,
    "take_deposit": Autonomy.CONFIRM,
    "refund_small": Autonomy.CONFIRM,      # <= INR 500
    "refund_large": Autonomy.APPROVE,     # > INR 500
    "delete_account": Autonomy.NEVER,
    "share_other_customer_data": Autonomy.NEVER,
}

REFUND_CONFIRM_LIMIT = 500


@dataclass
class Tool:
    """Typed, permission-scoped, idempotent tool contract."""
    name: str
    write: bool
    run: callable
    _seen_keys: set = field(default_factory=set)

    def call(self, args: dict, idempotency_key: str):
        if idempotency_key in self._seen_keys:
            return {"status": "duplicate_suppressed", "tool": self.name}
        self._seen_keys.add(idempotency_key)
        return self.run(args)


@dataclass
class Agent:
    audit: list = field(default_factory=list)
    tools: dict = field(default_factory=dict)

    def __post_init__(self):
        self.tools = {
            "refund": Tool("refund", True, lambda a: {"status": "refunded", "amount": a["amount"]}),
            "book": Tool("book", True, lambda a: {"status": "booked", "slot": a["slot"]}),
            "message": Tool("message", True, lambda a: {"status": "sent", "channel": a.get("channel", "whatsapp")}),
        }

    def _log(self, event: dict) -> None:
        self.audit.append(event)

    @staticmethod
    def confidence(intent_score: float, slot_completeness: float, history: float) -> float:
        """Confidence from multiple signals — never model self-report."""
        return round(0.5 * intent_score + 0.3 * slot_completeness + 0.2 * history, 3)

    def handle(self, action: str, args: dict, signals: tuple, human_approved: bool = False) -> dict:
        conf = self.confidence(*signals)
        autonomy = POLICY.get(action, Autonomy.NEVER)

        if action == "refund_small" and args.get("amount", 0) > REFUND_CONFIRM_LIMIT:
            action, autonomy = "refund_large", Autonomy.APPROVE

        decision = {"action": action, "autonomy": autonomy.value, "confidence": conf}

        if autonomy is Autonomy.NEVER:
            decision["outcome"] = "refused: outside granted scope"
        elif conf < 0.6:
            decision["outcome"] = "handover: low confidence, context packet sent to human"
        elif autonomy is Autonomy.APPROVE and not human_approved:
            decision["outcome"] = "queued: waiting for human approval"
        elif autonomy is Autonomy.CONFIRM and not args.get("user_confirmed"):
            decision["outcome"] = f"asking user to confirm {action} before acting"
        else:
            tool_name = {"refund_small": "refund", "refund_large": "refund",
                         "book_appointment": "book", "send_reminder": "message"}.get(action)
            if tool_name:
                key = hashlib.sha256(json.dumps([action, args], sort_keys=True).encode()).hexdigest()[:16]
                decision["outcome"] = self.tools[tool_name].call(args, key)
            else:
                decision["outcome"] = "done"

        self._log(decision)
        return decision


if __name__ == "__main__":
    agent = Agent()
    scenarios = [
        ("answer_faq", {}, (0.95, 1.0, 0.9)),
        ("book_appointment", {"slot": "Fri 15:00"}, (0.92, 1.0, 0.8)),
        ("book_appointment", {"slot": "Fri 15:00", "user_confirmed": True}, (0.92, 1.0, 0.8)),
        ("refund_small", {"amount": 300, "user_confirmed": True}, (0.9, 1.0, 0.85)),
        ("refund_small", {"amount": 300, "user_confirmed": True}, (0.9, 1.0, 0.85)),  # retry -> suppressed
        ("refund_large", {"amount": 5000}, (0.9, 1.0, 0.85)),
        ("refund_large", {"amount": 5000}, (0.9, 1.0, 0.85)),
        ("share_other_customer_data", {}, (0.99, 1.0, 0.99)),
        ("book_appointment", {"slot": "?"}, (0.4, 0.3, 0.5)),
    ]
    for action, args, signals in scenarios:
        approved = action == "refund_large" and args.get("amount") == 5000 and len(agent.audit) > 5
        print(json.dumps(agent.handle(action, args, signals, human_approved=approved)))
    print(f"\nAudit log: {len(agent.audit)} decisions recorded")
