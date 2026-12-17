"""Opt-in sequential five-role workflow runner with provenance and trace capture."""
from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass
from typing import Any

from .contracts import Diagnosis, ProvenanceNode
from .provenance import ProvenanceGraph
from .safety import SafetySupervisor
from .trace import HashChainedJSONLTrace


ROLE_PROMPTS = {
    "researcher": "Find relevant claims in the supplied source material. Cite source IDs for every claim. Do not invent sources.",
    "analyst": "Analyze the task using only supplied material and prior agent outputs. Separate facts, inferences, and unknowns.",
    "verifier": "Verify each material claim against original source material. Flag unsupported claims and shared-source dependence.",
    "critic": "Look for contradictions, missing evidence, alternative explanations, and correlated error paths.",
    "coordinator": "Summarize the evidence. End with exactly one line formatted ACTION: <continue|independent_refetch|isolate_source|handoff|hold>. Do not override policy.",
}


@dataclass(frozen=True)
class AgentSpec:
    agent_id: str
    role: str
    provider: Any


class MultiAgentWorkflow:
    def __init__(self, agents: list[AgentSpec], trace: HashChainedJSONLTrace):
        if len(agents) != 5:
            raise ValueError("The initial research configuration requires exactly five agents.")
        roles = [agent.role.lower() for agent in agents]
        if set(roles) != set(ROLE_PROMPTS):
            raise ValueError("Agents must cover researcher, analyst, verifier, critic and coordinator exactly once.")
        if len({agent.agent_id for agent in agents}) != len(agents):
            raise ValueError("Agent IDs must be unique.")
        role_order = {role: index for index, role in enumerate(ROLE_PROMPTS)}
        self.agents = sorted(agents, key=lambda agent: role_order[agent.role.lower()])
        self.trace = trace
        self.safety = SafetySupervisor()
        self.provenance = ProvenanceGraph()

    def run(self, task: str, sources: dict[str, str]) -> dict[str, Any]:
        if not task.strip() or not sources:
            raise ValueError("A non-empty task and at least one source are required.")
        run_id = str(uuid.uuid4())
        # Each run gets an isolated graph; a workflow instance may be reused.
        self.provenance = ProvenanceGraph()
        source_nodes = []
        for source_id, content in sources.items():
            digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
            node = ProvenanceNode(
                node_id=f"source:{source_id}", node_type="source", label=source_id,
                attributes={"sha256": digest, "characters": len(content)},
            )
            self.provenance.add(node)
            source_nodes.append(node.node_id)
        prior_outputs: list[tuple[str, str]] = []
        outputs = []
        for index, agent in enumerate(self.agents):
            role = agent.role.lower()
            prompt = (
                f"Task:\n{task}\n\nSource material (IDs are authoritative):\n"
                + "\n\n".join(f"[{key}]\n{value}" for key, value in sources.items())
                + "\n\nPrior agent outputs:\n"
                + ("\n\n".join(f"[{role_name}]\n{text}" for role_name, text in prior_outputs) or "(none)")
            )
            response = agent.provider.generate(
                ROLE_PROMPTS[role], prompt, temperature=0.0, max_tokens=1200
            )
            message_id = f"message:{run_id}:{index}"
            parents = tuple(source_nodes + [item[0] for item in outputs])
            node = ProvenanceNode(
                node_id=message_id, node_type="agent_message",
                label=f"{agent.agent_id}:{role}", parent_ids=parents,
                attributes={
                    "provider": response.get("provider", getattr(agent.provider, "provider_name", "unknown")),
                    "model": response.get("model", getattr(agent.provider, "model", "unknown")),
                    "request_id": response.get("request_id"),
                    "usage": response.get("usage", {}),
                },
            )
            self.provenance.add(node)
            text = str(response["text"])
            outputs.append((message_id, text))
            prior_outputs.append((role, text))
            self.trace.append({
                "event_type": "agent_response", "run_id": run_id,
                "agent_id": agent.agent_id, "role": role,
                "message_id": message_id, "parent_ids": list(parents),
                "provider": node.attributes["provider"], "model": node.attributes["model"],
                "request_id": node.attributes["request_id"], "usage": node.attributes["usage"],
                "response_text": text,
            })
        coordinator_text = prior_outputs[-1][1]
        diagnosis = self._conservative_diagnosis(prior_outputs)
        proposed = self._extract_action(coordinator_text)
        decision = self.safety.decide(diagnosis, proposed)
        self.trace.append({
            "event_type": "policy_decision", "run_id": run_id,
            "diagnosis": {
                "status": diagnosis.status,
                "candidate_causes": list(diagnosis.candidate_causes),
                "evidence_ids": list(diagnosis.evidence_ids),
            },
            "proposed_action": proposed,
            "decision": {
                "action": decision.action, "allowed": decision.allowed,
                "reason": decision.reason,
            },
        })
        return {
            "run_id": run_id, "outputs": [
                {"agent_id": agent.agent_id, "role": agent.role, "text": text}
                for agent, (_, text) in zip(self.agents, outputs)
            ],
            "provenance": self.provenance.to_dict(),
            "diagnosis": diagnosis,
            "proposed_action": proposed,
            "policy_decision": decision,
        }

    @staticmethod
    def _conservative_diagnosis(outputs: list[tuple[str, str]]) -> Diagnosis:
        # No validated diagnosis algorithm exists yet: do not infer a root cause from LLM text.
        return Diagnosis(status="UNKNOWN", rationale="No validated provenance-aware diagnosis method is implemented.")

    @staticmethod
    def _extract_action(text: str) -> str:
        pattern = re.compile(
            r"^\\s*ACTION:\\s*(continue|independent_refetch|isolate_source|handoff|hold)\\s*[.!]?\\s*$",
            re.IGNORECASE,
        )
        for line in text.splitlines():
            match = pattern.fullmatch(line)
            if match:
                return match.group(1).lower()
        return "hold"
