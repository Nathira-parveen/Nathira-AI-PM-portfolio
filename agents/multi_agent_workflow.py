"""Multi-agent workflow demo: orchestrator + specialists + critic.

Models the pattern from my LinkedIn writing: an orchestrator allocates
tasks to specialist agents (research, data, compliance, cost), runs them
in parallel branches with different mindsets, then a critic pass scores
and flags the combined answer before anything reaches the user.

Run:  python3 multi_agent_workflow.py
Pure standard library; specialist "agents" are deterministic functions so
the orchestration, guardrails and critic logic are what you are reading.
"""
from __future__ import annotations

import concurrent.futures
import json
from dataclasses import dataclass, field


@dataclass
class AgentResult:
    agent: str
    finding: str
    confidence: float
    flags: list = field(default_factory=list)


# --- Specialist agents: narrow scope, typed output, own guardrails ---

def research_agent(task: dict) -> AgentResult:
    return AgentResult("research", f"Market context gathered for '{task['question']}'", 0.86)


def data_agent(task: dict) -> AgentResult:
    return AgentResult("data", "Churn concentrated in accounts onboarded >90 days ago", 0.91)


def compliance_agent(task: dict) -> AgentResult:
    flags = []
    if task.get("contains_pii"):
        flags.append("PII present: redact before sharing externally")
    return AgentResult("compliance", "No regulated-advice boundary crossed", 0.95, flags)


def cost_agent(task: dict) -> AgentResult:
    return AgentResult("cost", "Estimated run cost within budget; cache hits 62%", 0.88)


SPECIALISTS = {
    "research": research_agent,
    "data": data_agent,
    "compliance": compliance_agent,
    "cost": cost_agent,
}


# --- Critic: scores the ensemble, flags weak links, can veto ---

def critic(results: list[AgentResult]) -> dict:
    avg = sum(r.confidence for r in results) / len(results)
    flags = [f for r in results for f in r.flags]
    weak = [r.agent for r in results if r.confidence < 0.7]
    verdict = "ship" if avg >= 0.8 and not weak else "revise"
    if any("PII" in f for f in flags):
        verdict = "ship with redaction"
    return {"mean_confidence": round(avg, 3), "weak_agents": weak,
            "flags": flags, "verdict": verdict}


# --- Orchestrator: routing, parallelism, budget, audit ---

@dataclass
class Orchestrator:
    max_parallel: int = 4
    audit: list = field(default_factory=list)

    def route(self, task: dict) -> list[str]:
        """Minimise complexity, not maximise agents: only needed specialists."""
        needed = ["research", "data"]
        if task.get("external_sharing") or task.get("contains_pii"):
            needed.append("compliance")
        if task.get("budget_sensitive", True):
            needed.append("cost")
        return needed

    def run(self, task: dict) -> dict:
        agents = self.route(task)
        self.audit.append({"event": "routed", "agents": agents})
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_parallel) as pool:
            results = list(pool.map(lambda name: SPECIALISTS[name](task), agents))
        review = critic(results)
        self.audit.append({"event": "critic", **review})
        return {
            "question": task["question"],
            "agents_used": agents,
            "findings": [vars(r) for r in results],
            "critic": review,
            "answer_released": review["verdict"].startswith("ship"),
        }


if __name__ == "__main__":
    orchestrator = Orchestrator()
    tasks = [
        {"question": "Why is enterprise churn rising?", "contains_pii": False},
        {"question": "Draft a customer-facing churn summary with account names",
         "contains_pii": True, "external_sharing": True},
    ]
    for task in tasks:
        print(json.dumps(orchestrator.run(task), indent=2))
    print(f"\nAudit events: {len(orchestrator.audit)}")
